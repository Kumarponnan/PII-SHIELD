"""
Script 04: Model Training
=========================
Trains a spaCy NER model on the combined dataset using en_core_web_lg
as the starting point (transfer learning from pre-trained vectors).

This script:
  1. Verifies train/dev splits exist
  2. Installs en_core_web_lg if not present
  3. Calls `spacy train` with the configs/config.cfg
  4. Saves the best model to ml/model-best/

Run:
    python ml/scripts/04_train.py
"""

import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
ML_DIR     = SCRIPT_DIR.parent
SPLIT_DIR  = ML_DIR / "data" / "splits"
CONFIG     = ML_DIR / "configs" / "config.cfg"
OUTPUT_DIR = ML_DIR  # spaCy saves model-best/ and model-last/ here


def check_splits():
    for split in ["train.spacy", "dev.spacy"]:
        p = SPLIT_DIR / split
        if not p.exists():
            print(f"❌ Missing: {p}")
            print("   Run 03_preprocess.py first.")
            sys.exit(1)
    print("✅ Splits found:")
    for split in ["train.spacy", "dev.spacy"]:
        p = SPLIT_DIR / split
        size_mb = p.stat().st_size / 1024 / 1024
        print(f"   {split}: {size_mb:.1f} MB")


def ensure_base_model():
    """Download en_core_web_lg if not installed."""
    try:
        import spacy
        spacy.load("en_core_web_lg")
        print("✅ en_core_web_lg already installed")
    except OSError:
        print("⬇  Downloading en_core_web_lg (base model for transfer learning)…")
        subprocess.check_call(
            [sys.executable, "-m", "spacy", "download", "en_core_web_lg"],
        )
        print("✅ en_core_web_lg installed")


def run_training():
    print("\n🚀 Starting spaCy training …")
    print(f"   Config : {CONFIG}")
    print(f"   Output : {OUTPUT_DIR}")
    print(f"   Splits : {SPLIT_DIR}")
    print()

    cmd = [
        sys.executable, "-m", "spacy", "train",
        str(CONFIG),
        "--output", str(OUTPUT_DIR),
        "--paths.train", str(SPLIT_DIR / "train.spacy"),
        "--paths.dev",   str(SPLIT_DIR / "dev.spacy"),
    ]

    result = subprocess.run(cmd, cwd=str(ML_DIR))
    if result.returncode != 0:
        print("\n❌ Training failed — check output above for errors")
        sys.exit(result.returncode)

    model_best = OUTPUT_DIR / "model-best"
    if model_best.exists():
        print(f"\n✅ Best model saved → {model_best}")
        print("   Run 05_evaluate.py to see performance metrics.")
    else:
        print("\n⚠  model-best not found — training may have been interrupted")


if __name__ == "__main__":
    print("=" * 65)
    print("  PII Shield — NER Model Training")
    print("=" * 65)
    check_splits()
    ensure_base_model()
    run_training()
