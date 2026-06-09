"""
Script 01: Dataset Acquisition
================================
Downloads public PII/NER datasets from HuggingFace Hub and saves them
as raw JSONL files for preprocessing.

Datasets acquired:
  1. ai4privacy/pii-masking-200k  (CC BY 4.0) — comprehensive PII
  2. conll2003                    (MIT)        — classic NER
  3. wikiann / en                 (CC BY-SA)   — multilingual NER

Run:
    python ml/scripts/01_download_datasets.py
"""

import json
import os
import sys
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).parent
ML_DIR     = SCRIPT_DIR.parent
RAW_DIR    = ML_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

LOG_PATH = ML_DIR / "data" / "dataset_log.json"

print("=" * 65)
print("  PII Shield — Dataset Acquisition")
print("=" * 65)


# ── Helper ─────────────────────────────────────────────────────────────────────
def save_jsonl(records: list, path: Path):
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"  ✅ Saved {len(records):,} records → {path.name}")


def load_jsonl(path: Path) -> list:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


# ══════════════════════════════════════════════════════════════════════════════
# Dataset 1: ai4privacy/pii-masking-200k
# ══════════════════════════════════════════════════════════════════════════════
def download_ai4privacy():
    out = RAW_DIR / "ai4privacy.jsonl"
    if out.exists():
        records = load_jsonl(out)
        print(f"  ⏭  ai4privacy already cached ({len(records):,} records)")
        return len(records)

    print("\n[1/3] Downloading ai4privacy/pii-masking-200k …")
    try:
        from datasets import load_dataset
        ds = load_dataset("ai4privacy/pii-masking-200k", split="train",
                          trust_remote_code=True)

        records = []
        for row in ds:
            # Each row has: 'source_text', 'privacy_mask' (list of span dicts)
            source = row.get("source_text", "")
            masks  = row.get("privacy_mask", [])
            if not source or not masks:
                continue

            spans = []
            for m in masks:
                label = m.get("label", "")
                value = m.get("value", "")
                if not label or not value:
                    continue
                # Find span position in source_text
                start = source.find(value)
                if start == -1:
                    continue
                end = start + len(value)
                spans.append({
                    "start": start,
                    "end":   end,
                    "label": label,
                    "text":  value,
                })
            if spans:
                records.append({"text": source, "spans": spans, "source": "ai4privacy"})

        save_jsonl(records, out)
        return len(records)

    except Exception as e:
        print(f"  ❌ ai4privacy download failed: {e}")
        return 0


# ══════════════════════════════════════════════════════════════════════════════
# Dataset 2: CoNLL-2003
# ══════════════════════════════════════════════════════════════════════════════
def download_conll2003():
    out = RAW_DIR / "conll2003.jsonl"
    if out.exists():
        records = load_jsonl(out)
        print(f"  ⏭  CoNLL-2003 already cached ({len(records):,} records)")
        return len(records)

    print("\n[2/3] Downloading CoNLL-2003 …")
    try:
        from datasets import load_dataset
        ds = load_dataset("conll2003", trust_remote_code=True)

        # CoNLL label map (BIO tags → entity type)
        CONLL_LABELS = {
            "B-PER": "PERSON", "I-PER": "PERSON",
            "B-ORG": "ORGANIZATION", "I-ORG": "ORGANIZATION",
            "B-LOC": "LOCATION", "I-LOC": "LOCATION",
            "B-MISC": "MISC", "I-MISC": "MISC",
            "O": None,
        }

        records = []
        for split_name in ["train", "validation", "test"]:
            split = ds[split_name]
            for row in split:
                tokens = row["tokens"]
                ner_tags = row["ner_tags"]
                tag_names = split.features["ner_tags"].feature.names

                text = " ".join(tokens)
                spans = []
                pos = 0
                current_entity = None

                for i, (tok, tag_idx) in enumerate(zip(tokens, ner_tags)):
                    tag = tag_names[tag_idx]
                    label = CONLL_LABELS.get(tag)
                    tok_start = text.index(tok, pos)
                    tok_end = tok_start + len(tok)
                    pos = tok_end

                    if tag.startswith("B-"):
                        if current_entity:
                            spans.append(current_entity)
                        current_entity = {
                            "start": tok_start, "end": tok_end,
                            "label": label, "text": tok
                        }
                    elif tag.startswith("I-") and current_entity:
                        current_entity["end"] = tok_end
                        current_entity["text"] = text[current_entity["start"]:tok_end]
                    else:
                        if current_entity:
                            spans.append(current_entity)
                            current_entity = None

                if current_entity:
                    spans.append(current_entity)

                if spans:
                    records.append({"text": text, "spans": spans,
                                    "source": f"conll2003-{split_name}"})

        save_jsonl(records, out)
        return len(records)

    except Exception as e:
        print(f"  ❌ CoNLL-2003 download failed: {e}")
        return 0


# ══════════════════════════════════════════════════════════════════════════════
# Dataset 3: WikiANN (English)
# ══════════════════════════════════════════════════════════════════════════════
def download_wikiann():
    out = RAW_DIR / "wikiann.jsonl"
    if out.exists():
        records = load_jsonl(out)
        print(f"  ⏭  WikiANN already cached ({len(records):,} records)")
        return len(records)

    print("\n[3/3] Downloading WikiANN (en) …")
    try:
        from datasets import load_dataset
        ds = load_dataset("wikiann", "en", trust_remote_code=True)

        WIKIANN_MAP = {
            "B-PER": "PERSON", "I-PER": "PERSON",
            "B-ORG": "ORGANIZATION", "I-ORG": "ORGANIZATION",
            "B-LOC": "LOCATION", "I-LOC": "LOCATION",
            "O": None,
        }

        records = []
        for split_name in ["train", "validation", "test"]:
            split = ds[split_name]
            for row in split:
                tokens = row["tokens"]
                spans_raw = row["spans"]  # WikiANN provides ready spans

                text = " ".join(tokens)
                spans = []
                for sp in spans_raw:
                    entity_type = WIKIANN_MAP.get(sp.get("type", ""), None)
                    if not entity_type:
                        continue
                    span_text = sp.get("span", "")
                    start = text.find(span_text)
                    if start == -1:
                        continue
                    spans.append({
                        "start": start, "end": start + len(span_text),
                        "label": entity_type, "text": span_text,
                    })

                if spans:
                    records.append({"text": text, "spans": spans,
                                    "source": f"wikiann-{split_name}"})

        save_jsonl(records, out)
        return len(records)

    except Exception as e:
        print(f"  ❌ WikiANN download failed: {e}")
        return 0


# ══════════════════════════════════════════════════════════════════════════════
# Summary Log
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    counts = {}
    counts["ai4privacy"]  = download_ai4privacy()
    counts["conll2003"]   = download_conll2003()
    counts["wikiann"]     = download_wikiann()

    total = sum(counts.values())

    log = {
        "datasets": [
            {
                "name": "ai4privacy/pii-masking-200k",
                "source_url": "https://huggingface.co/datasets/ai4privacy/pii-masking-200k",
                "license": "CC BY 4.0",
                "records": counts["ai4privacy"],
                "entities": ["PERSON", "EMAIL", "PHONE", "ORG", "LOC", "ADDRESS", "50+ more"],
                "reason": "Largest and most diverse public PII dataset; purpose-built for PII masking tasks",
            },
            {
                "name": "CoNLL-2003",
                "source_url": "https://huggingface.co/datasets/conll2003",
                "license": "MIT",
                "records": counts["conll2003"],
                "entities": ["PERSON", "ORGANIZATION", "LOCATION", "MISC"],
                "reason": "Gold-standard NER benchmark; high-quality human annotations",
            },
            {
                "name": "WikiANN (en)",
                "source_url": "https://huggingface.co/datasets/wikiann",
                "license": "CC BY-SA 3.0",
                "records": counts["wikiann"],
                "entities": ["PERSON", "ORGANIZATION", "LOCATION"],
                "reason": "Wikipedia-derived NER; broad coverage of real-world named entities",
            },
        ],
        "total_records": total,
    }

    with open(LOG_PATH, "w") as f:
        json.dump(log, f, indent=2)

    print("\n" + "=" * 65)
    print(f"  Dataset Acquisition Complete")
    print(f"  {'ai4privacy':20s}: {counts['ai4privacy']:>8,} records")
    print(f"  {'CoNLL-2003':20s}: {counts['conll2003']:>8,} records")
    print(f"  {'WikiANN':20s}: {counts['wikiann']:>8,} records")
    print(f"  {'TOTAL':20s}: {total:>8,} records")
    print(f"\n  Log saved → {LOG_PATH}")
    print("=" * 65)
