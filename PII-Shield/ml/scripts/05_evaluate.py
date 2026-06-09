"""
Script 05: Evaluation
=====================
Evaluates the trained model on the held-out test set and prints:
  - Overall Precision / Recall / F1 (micro-averaged)
  - Per-entity-type P / R / F1
  - Confusion matrix (predicted vs actual labels)
  - Comparison against the baseline en_core_web_sm

Run:
    python ml/scripts/05_evaluate.py
"""

import json
from collections import defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
ML_DIR     = SCRIPT_DIR.parent
SPLIT_DIR  = ML_DIR / "data" / "splits"
RESULTS    = ML_DIR / "data" / "evaluation_results.json"


def load_test_docs(model_path: str):
    import spacy
    from spacy.tokens import DocBin

    nlp      = spacy.load(model_path)
    test_bin = SPLIT_DIR / "test.spacy"
    if not test_bin.exists():
        raise FileNotFoundError(f"test.spacy not found at {test_bin}")

    db   = DocBin().from_disk(test_bin)
    docs = list(db.get_docs(nlp.vocab))
    return nlp, docs


def evaluate_model(nlp, test_docs: list, model_label: str) -> dict:
    """
    Run the model on each test document (text only) and compare predictions
    against gold spans.
    """
    from spacy.scorer import Scorer
    from spacy.training import Example

    examples = []
    for gold_doc in test_docs:
        pred_doc = nlp(gold_doc.text)
        example  = Example(pred_doc, gold_doc)
        examples.append(example)

    scores = Scorer.score_spans(examples, "ents")

    # Per-entity scores
    per_type = {}
    for label, label_scores in scores.get("ents_per_type", {}).items():
        per_type[label] = {
            "precision": round(label_scores.get("p", 0) * 100, 2),
            "recall":    round(label_scores.get("r", 0) * 100, 2),
            "f1":        round(label_scores.get("f", 0) * 100, 2),
        }

    return {
        "model":     model_label,
        "precision": round(scores.get("ents_p", 0) * 100, 2),
        "recall":    round(scores.get("ents_r", 0) * 100, 2),
        "f1":        round(scores.get("ents_f", 0) * 100, 2),
        "per_type":  per_type,
    }


def confusion_matrix(nlp, test_docs: list) -> dict:
    """Build a confusion matrix: actual_label → {predicted_label: count}"""
    matrix = defaultdict(lambda: defaultdict(int))

    for gold_doc in test_docs:
        pred_doc = nlp(gold_doc.text)

        gold_spans = {(e.start_char, e.end_char): e.label_ for e in gold_doc.ents}
        pred_spans = {(e.start_char, e.end_char): e.label_ for e in pred_doc.ents}

        # Matched spans
        for span_key, gold_label in gold_spans.items():
            pred_label = pred_spans.get(span_key, "MISSED")
            matrix[gold_label][pred_label] += 1

        # False positives (predicted but not in gold)
        for span_key, pred_label in pred_spans.items():
            if span_key not in gold_spans:
                matrix["FALSE_POSITIVE"][pred_label] += 1

    return {k: dict(v) for k, v in matrix.items()}


def print_results(results: dict):
    print("\n" + "=" * 65)
    print(f"  Model : {results['model']}")
    print("=" * 65)
    print(f"  Overall Precision : {results['precision']:6.2f}%")
    print(f"  Overall Recall    : {results['recall']:6.2f}%")
    print(f"  Overall F1        : {results['f1']:6.2f}%")
    print()
    print(f"  {'Entity Type':<22} {'Precision':>10} {'Recall':>10} {'F1':>10}")
    print("  " + "-" * 55)
    for label, scores in sorted(results["per_type"].items()):
        print(f"  {label:<22} {scores['precision']:>9.2f}%"
              f" {scores['recall']:>9.2f}%"
              f" {scores['f1']:>9.2f}%")
    print("=" * 65)


def print_confusion(matrix: dict):
    print("\n  Confusion Matrix (rows=actual, cols=predicted):")
    all_labels = sorted(set(
        list(matrix.keys()) +
        [v for row in matrix.values() for v in row.keys()]
    ))
    header = f"  {'ACTUAL \\ PREDICTED':<22} " + " ".join(f"{l[:8]:>8}" for l in all_labels)
    print(header)
    print("  " + "-" * len(header))
    for actual in sorted(matrix.keys()):
        row = matrix[actual]
        line = f"  {actual:<22} " + " ".join(
            f"{row.get(pred, 0):>8}" for pred in all_labels
        )
        print(line)


if __name__ == "__main__":
    import spacy

    print("=" * 65)
    print("  PII Shield — Model Evaluation")
    print("=" * 65)

    model_best = ML_DIR / "model-best"
    if not model_best.exists():
        print("❌ model-best not found. Run 04_train.py first.")
        raise SystemExit(1)

    # ── Evaluate trained model ────────────────────────────────────────────────
    print("\n[1/3] Evaluating trained model (model-best) …")
    try:
        nlp_trained, test_docs = load_test_docs(str(model_best))
        trained_results = evaluate_model(nlp_trained, test_docs, "PII-Shield Fine-Tuned")
        print_results(trained_results)

        print("\n[2/3] Building confusion matrix …")
        cm = confusion_matrix(nlp_trained, test_docs)
        print_confusion(cm)
    except Exception as e:
        print(f"❌ Trained model evaluation failed: {e}")
        trained_results = {}
        cm = {}

    # ── Evaluate baseline ─────────────────────────────────────────────────────
    print("\n[3/3] Evaluating baseline (en_core_web_sm) …")
    try:
        nlp_base     = spacy.load("en_core_web_sm")
        _, test_docs = load_test_docs(str(model_best))  # reload docs
        base_results = evaluate_model(nlp_base, test_docs, "Baseline en_core_web_sm")
        print_results(base_results)
    except Exception as e:
        print(f"⚠  Baseline evaluation skipped: {e}")
        base_results = {}

    # ── Save results ──────────────────────────────────────────────────────────
    output = {
        "trained_model": trained_results,
        "baseline":      base_results,
        "confusion_matrix": cm,
    }
    with open(RESULTS, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n✅ Full results saved → {RESULTS}")

    # ── Improvement summary ───────────────────────────────────────────────────
    if trained_results and base_results:
        delta = trained_results.get("f1", 0) - base_results.get("f1", 0)
        sign  = "+" if delta >= 0 else ""
        print(f"\n  F1 improvement over baseline: {sign}{delta:.2f}%")
