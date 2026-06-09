# PII Shield — ML Training Pipeline

End-to-end pipeline for training a production-grade PII Named Entity Recognition model.

---

## Dataset Registry

| # | Dataset | Source | License | Records | Entity Types | Reason |
|---|---------|--------|---------|---------|-------------|--------|
| 1 | **ai4privacy/pii-masking-200k** | [HuggingFace](https://huggingface.co/datasets/ai4privacy/pii-masking-200k) | CC BY 4.0 | ~200,000 | PERSON, EMAIL, PHONE, ORG, LOC, ADDRESS, 50+ more | Largest purpose-built PII masking dataset; research use permitted |
| 2 | **CoNLL-2003** | [HuggingFace](https://huggingface.co/datasets/conll2003) | MIT | ~22,000 | PERSON, ORG, LOC, MISC | Gold-standard NER benchmark with human annotations |
| 3 | **WikiANN (en)** | [HuggingFace](https://huggingface.co/datasets/wikiann) | CC BY-SA 3.0 | ~20,000 | PERSON, ORG, LOC | Wikipedia-derived; broad real-world entity coverage |
| 4 | **Synthetic Indian PII** | Generated (this project) | MIT | ~17,000 | AADHAAR, PAN, PASSPORT, PHONE, PERSON, ORG, LOC | No public dataset covers Indian identifiers; generated per official format rules |

**Total training data**: ~259,000 records

---

## Indian PII Generation Methodology

### Aadhaar Numbers
- **Format**: 12 digits, first digit 2–9
- **Display**: `XXXX XXXX XXXX`
- **Source**: UIDAI format specification
- **Context**: Generated in 7 sentence templates with realistic context

### PAN Numbers  
- **Format**: `[A-Z]{5}[0-9]{4}[A-Z]`
- **Example**: `ABCDE1234F`
- **Source**: Income Tax Department format
- **Context**: Tax filing, KYC, financial transaction templates

### Indian Passports
- **Format**: `[A-Z][0-9]{7}` (Indian series single letter + 7 digits)
- **Example**: `Z1234567`
- **Source**: Ministry of External Affairs format
- **Context**: Visa, travel, immigration templates

### Indian Mobile Numbers
- **Format**: `[6-9][0-9]{9}` with 6 display variants (+91, 0-prefix, spaced)
- **Source**: TRAI numbering plan
- **Context**: Contact, OTP, registration templates

---

## Running the Pipeline

### Prerequisites
```powershell
# From PII-Shield/backend/
.\venv\Scripts\Activate.ps1
pip install datasets huggingface_hub scikit-learn pandas
```

### Full pipeline (all 5 stages)
```powershell
python ml/run_pipeline.py
```

### Individual stages
```powershell
python ml/scripts/01_download_datasets.py   # Download from HuggingFace
python ml/scripts/02_generate_synthetic.py  # Generate Indian PII data
python ml/scripts/03_preprocess.py          # Normalize + split
python ml/scripts/04_train.py               # Train NER model
python ml/scripts/05_evaluate.py            # Evaluate + compare baseline
```

### Resume from a specific step
```powershell
python ml/run_pipeline.py --from-step 3     # Start from preprocessing
python ml/run_pipeline.py --only-eval       # Only run evaluation
```

---

## Directory Structure

```
ml/
├── scripts/
│   ├── 01_download_datasets.py   ← HuggingFace downloads
│   ├── 02_generate_synthetic.py  ← Indian PII synthesis
│   ├── 03_preprocess.py          ← Normalize + split → .spacy
│   ├── 04_train.py               ← spaCy NER training
│   └── 05_evaluate.py            ← P/R/F1 + confusion matrix
├── configs/
│   └── config.cfg                ← spaCy training configuration
├── data/
│   ├── raw/                      ← Downloaded JSONL files
│   ├── processed/                ← normalized.jsonl
│   ├── splits/                   ← train.spacy, dev.spacy, test.spacy
│   ├── dataset_log.json          ← Dataset registry with record counts
│   └── evaluation_results.json  ← Final P/R/F1 results
├── model-best/                   ← Best trained model (output)
├── model-last/                   ← Last checkpoint (output)
├── run_pipeline.py               ← Master runner
└── requirements_ml.txt           ← ML-specific dependencies
```

---

## Integration

After training, the model is loaded in `backend/pii_detector.py`:

```python
# Automatically uses ml/model-best/ if it exists
# Falls back to en_core_web_sm if not trained yet
MODEL_PATH = Path(__file__).parent.parent / "ml" / "model-best"
if MODEL_PATH.exists():
    nlp_model = str(MODEL_PATH)
else:
    nlp_model = "en_core_web_sm"
```

---

## Expected Performance (target)

| Entity | Precision | Recall | F1 |
|--------|-----------|--------|-----|
| PERSON | >85% | >82% | >83% |
| EMAIL_ADDRESS | >98% | >97% | >97% |
| PHONE_NUMBER | >90% | >88% | >89% |
| LOCATION | >80% | >78% | >79% |
| ORGANIZATION | >78% | >75% | >76% |
| AADHAAR | >99% | >98% | >98% |
| PAN | >99% | >99% | >99% |
| PASSPORT | >97% | >96% | >96% |

*Actual results shown in `data/evaluation_results.json` after training.*
