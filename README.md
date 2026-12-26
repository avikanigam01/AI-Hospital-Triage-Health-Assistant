# AI-Hospital-Triage-Health-Assistant

An educational Python prototype that explores two classification tasks from the same six inputs. One model predicts a triage label and another predicts a department. **For software demonstrations only. Never use this prototype for patient care or routing decisions.**

[See a completed synthetic run](https://github.com/avikanigam01/AI-Hospital-Triage-Health-Assistant/actions/runs/51922079801) · [Inspect the evaluator](evaluate_models.py) · [Read the tests](test_evaluation.py)

## What the demo shows

The original training script fits models on all supplied rows. The separate evaluation path lets a reviewer compare a random forest with a simple majority baseline on held-out examples without loading saved model files or uploading data.

```mermaid
flowchart LR
  A[Streamlit interface] --> B[Feature preprocessing]
  B --> C[Saved classifiers]
  C --> D[Triage and department labels]
  E[Synthetic fixture] --> F[Group identical inputs]
  F --> G[Training groups]
  F --> H[Held-out groups]
  G --> I[Fit encoder and classifiers]
  I --> J[Score predictions]
  H --> J
  J --> K[JSON report in GitHub Actions]
```

## Reproduce the benchmark

Use a clean Python 3.12 environment at the repository root. The [workflow](.github/workflows/evaluate.yml) runs these steps on GitHub. No credentials or environment variables are required.

```bash
python -m pip install --only-binary=:all: pandas==2.2.3 numpy==2.2.6 scikit-learn==1.6.1 joblib==1.4.2 scipy==1.15.3 threadpoolctl==3.6.0
python -m unittest -v test_evaluation
python evaluate_models.py
```

The optional --csv path accepts approved, non-sensitive examples with Age, Temperature_C, Heart_Rate, Pain_Level, Primary_Symptom, Duration_Days, Triage_Level and Recommended_Department. Keep private data out of the repository and CI logs.

## Reading the output

The seeded split reserves 20% of unique input groups. The encoder learns categories from training rows only. The evaluator rejects unseen symptoms and insufficient class coverage. Each target has its own 100-tree forest and majority baseline. Confusion matrix rows represent actual labels and columns represent predictions in the reported label order.

| Synthetic task | Majority macro F1 | Forest macro F1 |
| --- | ---: | ---: |
| Triage label | 0.095 | 1.000 |
| Department label | 0.314 | 1.000 |

[Run 2](https://github.com/avikanigam01/AI-Hospital-Triage-Health-Assistant/actions/runs/51922079801) used 96 training rows and 24 held-out rows. The generator encodes one answer in the symptom code and the other in duration parity. Perfect scores on these artificial rules carry **no evidence of clinical performance**.

## Verification and limits

Six tests cover repeatability and row accounting, duplicate isolation, unseen categories, missing values, single-class rejection and the application's feature order with a mock encoder. Five more [explorer tests](test_explorer.py) cover the prediction contract, invalid inputs, malformed model outputs, submission and reset, and safe failure. [Run 4](https://github.com/avikanigam01/AI-Hospital-Triage-Health-Assistant/actions/runs/51924559759) passed all 11 checks and captured 390px and 1366px previews in a seven-day artifact. The browser opens the initial page. Submission tests inject a test double. Neither path validates stored model files. A single split cannot measure variability. Identical-input grouping cannot ensure patient independence. Integer codes also introduce artificial ordering.

## Try the interface

In the benchmark environment install Streamlit 1.51.0, then run `python -m streamlit run app.py`. Use fictional values in the sidebar. The case preview works before model loading. Only run inference with independently verified trusted model files. A missing or incompatible model produces an error instead of a fallback label. The score is uncalibrated. The separate lookup rules are illustrative only.

## Roadmap

- [x] Compare two models per target and report per-class recall.
- [x] Exercise the Streamlit form with synthetic inputs and isolated test doubles.
- [ ] Document data provenance and permitted uses before any dataset evaluation.
- [ ] Compare one-hot encoding across repeated grouped splits and report variation.

The offline evaluation, tests, workflow and this documentation were prepared with Codex for review. The Codex-assisted interface changes preserve the original training path.
