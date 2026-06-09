"""
run_pipeline.py — Master Pipeline Runner
==========================================
Runs all 5 pipeline stages in sequence:
  01. Download public datasets (HuggingFace)
  02. Generate synthetic Indian PII data
  03. Preprocess, normalize, and split
  04. Train spaCy NER model
  05. Evaluate and compare against baseline

Usage:
    # Full pipeline
    python ml/run_pipeline.py

    # Skip already-done stages (e.g. restart from preprocessing)
    python ml/run_pipeline.py --from-step 3

    # Only run evaluation on existing model
    python ml/run_pipeline.py --only-eval
"""

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent / "scripts"


def run(script_name: str, label: str):
    script = SCRIPT_DIR / script_name
    print(f"\n{'='*65}")
    print(f"  STAGE: {label}")
    print(f"{'='*65}")
    result = subprocess.run([sys.executable, str(script)])
    if result.returncode != 0:
        print(f"\n❌ Stage failed: {label}")
        sys.exit(result.returncode)
    print(f"\n✅ {label} complete")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PII Shield ML Pipeline")
    parser.add_argument("--from-step", type=int, default=1,
                        help="Start from this step (1–5)")
    parser.add_argument("--only-eval", action="store_true",
                        help="Only run evaluation (step 5)")
    args = parser.parse_args()

    stages = [
        (1, "01_download_datasets.py",  "Dataset Acquisition"),
        (2, "02_generate_synthetic.py", "Synthetic Data Generation"),
        (3, "03_preprocess.py",         "Preprocessing & Splitting"),
        (4, "04_train.py",              "Model Training"),
        (5, "05_evaluate.py",           "Evaluation"),
    ]

    if args.only_eval:
        args.from_step = 5

    print("🛡️  PII Shield — Full ML Pipeline")
    for step_num, script, label in stages:
        if step_num < args.from_step:
            print(f"  ⏭  Skipping step {step_num}: {label}")
            continue
        run(script, f"Step {step_num}/{len(stages)}: {label}")

    print(f"\n{'='*65}")
    print("  🎉 Pipeline complete!")
    print(f"  Model → ml/model-best/")
    print(f"  Results → ml/data/evaluation_results.json")
    print(f"{'='*65}")
