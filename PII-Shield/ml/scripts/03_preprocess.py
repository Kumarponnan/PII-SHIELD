"""
Script 03: Preprocessing — Normalize, Merge, Split
====================================================
Reads all raw JSONL files, normalizes entity labels to the unified
PII Shield schema, validates span integrity, removes duplicates,
and produces train/dev/test spaCy binary files ready for training.

Label normalization map:
  Public dataset labels → PII Shield labels
  PERSON        → PERSON
  PER           → PERSON
  ORG           → ORGANIZATION
  LOC / GPE     → LOCATION
  EMAIL         → EMAIL_ADDRESS
  PHONE         → PHONE_NUMBER
  AADHAAR       → AADHAAR
  PAN           → PAN
  PASSPORT      → PASSPORT
  PHONE_NUMBER  → PHONE_NUMBER  (already correct)
  EMAIL_ADDRESS → EMAIL_ADDRESS
  MISC          → (dropped — too ambiguous)
  O             → (dropped)

Run:
    python ml/scripts/03_preprocess.py
"""

import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import spacy
from spacy.tokens import DocBin
from spacy.training import Example

SCRIPT_DIR = Path(__file__).parent
ML_DIR     = SCRIPT_DIR.parent
RAW_DIR    = ML_DIR / "data" / "raw"
PROC_DIR   = ML_DIR / "data" / "processed"
SPLIT_DIR  = ML_DIR / "data" / "splits"

PROC_DIR.mkdir(parents=True, exist_ok=True)
SPLIT_DIR.mkdir(parents=True, exist_ok=True)

random.seed(42)

# ── Label normalization ────────────────────────────────────────────────────────
LABEL_MAP = {
    # ai4privacy labels
    "NAME":             "PERSON",
    "FIRSTNAME":        "PERSON",
    "LASTNAME":         "PERSON",
    "FULLNAME":         "PERSON",
    "USERNAME":         "PERSON",
    "EMAIL":            "EMAIL_ADDRESS",
    "EMAIL_ADDRESS":    "EMAIL_ADDRESS",
    "PHONE":            "PHONE_NUMBER",
    "PHONE_NUMBER":     "PHONE_NUMBER",
    "PHONEIMEI":        "PHONE_NUMBER",
    "STREET":           "LOCATION",
    "CITY":             "LOCATION",
    "ZIPCODE":          "LOCATION",
    "COUNTRY":          "LOCATION",
    "STATE":            "LOCATION",
    "LOC":              "LOCATION",
    "GPE":              "LOCATION",
    "LOCATION":         "LOCATION",
    "COMPANY":          "ORGANIZATION",
    "ORGANIZATION":     "ORGANIZATION",
    "ORG":              "ORGANIZATION",
    "CREDITCARDNUMBER": "CREDIT_CARD",
    "SSN":              "SSN",
    "DOB":              "DATE",
    "DATE":             "DATE",
    "IP":               "IP_ADDRESS",
    "IP_ADDRESS":       "IP_ADDRESS",
    "URL":              "URL",
    # CoNLL / WikiANN
    "PERSON":           "PERSON",
    "PER":              "PERSON",
    # Synthetic
    "AADHAAR":          "AADHAAR",
    "PAN":              "PAN",
    "PASSPORT":         "PASSPORT",
    "MOBILE":           "PHONE_NUMBER",
    # Dropped
    "MISC":             None,
    "O":                None,
    "TIME":             None,
    "ORDINAL":          None,
    "CARDINAL":         None,
    "PRODUCT":          None,
    "EVENT":            None,
    "WORK_OF_ART":      None,
    "FAC":              None,
    "NORP":             None,
    "LAW":              None,
    "LANGUAGE":         None,
    "PERCENT":          None,
    "MONEY":            None,
    "QUANTITY":         None,
}

# Entity types that are kept in the final model
KEPT_LABELS = {
    "PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "LOCATION",
    "ORGANIZATION", "AADHAAR", "PAN", "PASSPORT",
    "CREDIT_CARD", "IP_ADDRESS", "URL",
}


def normalize_label(raw_label: str) -> str | None:
    normalized = LABEL_MAP.get(raw_label.upper(), raw_label.upper())
    if normalized not in KEPT_LABELS:
        return None
    return normalized


def load_all_raw() -> list:
    all_records = []
    for jsonl_path in sorted(RAW_DIR.glob("*.jsonl")):
        count = 0
        with open(jsonl_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                    all_records.append(r)
                    count += 1
                except json.JSONDecodeError:
                    continue
        print(f"  Loaded {count:>7,} records from {jsonl_path.name}")
    return all_records


def validate_and_normalize(records: list) -> list:
    """
    Normalize labels, validate span positions, drop records with no valid spans.
    """
    valid = []
    skipped = 0

    for rec in records:
        text  = rec.get("text", "")
        spans = rec.get("spans", [])
        if not text or not spans:
            skipped += 1
            continue

        normalized_spans = []
        for sp in spans:
            raw_label = sp.get("label", "")
            label = normalize_label(raw_label)
            if label is None:
                continue

            start = sp.get("start", 0)
            end   = sp.get("end", 0)

            # Validate bounds
            if start < 0 or end > len(text) or start >= end:
                continue

            # Validate text match (allow whitespace differences)
            span_text = text[start:end]
            if not span_text.strip():
                continue

            normalized_spans.append({
                "start": start, "end": end,
                "label": label, "text": span_text,
            })

        if not normalized_spans:
            skipped += 1
            continue

        valid.append({
            "text":   text,
            "spans":  normalized_spans,
            "source": rec.get("source", "unknown"),
        })

    print(f"  Validated: {len(valid):,} kept, {skipped:,} skipped")
    return valid


def deduplicate(records: list) -> list:
    seen = set()
    unique = []
    for r in records:
        key = r["text"].strip().lower()
        if key not in seen:
            seen.add(key)
            unique.append(r)
    print(f"  Deduplication: {len(records):,} → {len(unique):,} records")
    return unique


def records_to_spacy(records: list, nlp) -> DocBin:
    db = DocBin()
    errors = 0
    for rec in records:
        text  = rec["text"]
        spans = rec["spans"]
        doc   = nlp.make_doc(text)
        ents  = []
        for sp in spans:
            span = doc.char_span(sp["start"], sp["end"], label=sp["label"],
                                 alignment_mode="contract")
            if span is None:
                span = doc.char_span(sp["start"], sp["end"], label=sp["label"],
                                     alignment_mode="expand")
            if span is not None:
                ents.append(span)

        try:
            doc.ents = spacy.util.filter_spans(ents)
        except Exception:
            errors += 1
            continue
        db.add(doc)
    if errors:
        print(f"  ⚠  {errors} docs had span conflicts and were skipped")
    return db


if __name__ == "__main__":
    print("=" * 65)
    print("  PII Shield — Preprocessing & Splitting")
    print("=" * 65)

    # 1. Load
    print("\n[1/5] Loading raw JSONL files …")
    all_records = load_all_raw()
    print(f"  Total raw records: {len(all_records):,}")

    # 2. Normalize + Validate
    print("\n[2/5] Normalizing and validating …")
    valid_records = validate_and_normalize(all_records)

    # 3. Deduplicate
    print("\n[3/5] Deduplicating …")
    unique_records = deduplicate(valid_records)

    # 4. Stats
    print("\n[4/5] Entity distribution …")
    label_counter: Counter = Counter()
    for r in unique_records:
        for sp in r["spans"]:
            label_counter[sp["label"]] += 1
    for label, cnt in label_counter.most_common():
        print(f"  {label:20s}: {cnt:>8,}")

    # 5. Split 80/10/10
    print("\n[5/5] Splitting 80/10/10 and serializing to .spacy …")
    random.shuffle(unique_records)
    n     = len(unique_records)
    n_dev = max(1, int(n * 0.10))
    n_tst = max(1, int(n * 0.10))

    train_records = unique_records[: n - n_dev - n_tst]
    dev_records   = unique_records[n - n_dev - n_tst : n - n_tst]
    test_records  = unique_records[n - n_tst :]

    print(f"  Train : {len(train_records):,}")
    print(f"  Dev   : {len(dev_records):,}")
    print(f"  Test  : {len(test_records):,}")

    # Blank spaCy pipeline for doc creation
    nlp = spacy.blank("en")

    for split_name, split_data in [
        ("train", train_records),
        ("dev",   dev_records),
        ("test",  test_records),
    ]:
        db   = records_to_spacy(split_data, nlp)
        path = SPLIT_DIR / f"{split_name}.spacy"
        db.to_disk(path)
        print(f"  ✅ {split_name:5s}.spacy → {len(split_data):,} docs → {path}")

    # Also save normalized JSONL for inspection
    norm_path = PROC_DIR / "normalized.jsonl"
    with open(norm_path, "w", encoding="utf-8") as f:
        for r in unique_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"\n  Normalized JSONL → {norm_path}")
    print("=" * 65)
