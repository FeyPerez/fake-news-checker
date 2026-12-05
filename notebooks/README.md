# Notebooks

Run order and what each notebook does. Outputs are cleared; results are in `../docs/results/`.
Datasets and model files are NOT in this repository (see the main README for where to get them).

| Notebook | What it does | Where it ran |
|---|---|---|
| `Labs_1-3_and_Improvements.ipynb` | Lab 1 cleaning, EDA and splits (§2.4-2.9), Lab 1 models (§4), Lab 2 features and tuning (L2.1-L2.8), Lab 3 explanations and checks (L3.0-L3.9); Part B improvement runs (P, A, G, V cells); final model training (V2F) and the one-time locked test (Z-v2) | VS Code (laptop), Colab, Kaggle |
| `kaggle_xlmr_large_512.ipynb` | Kaggle copy for the XLM-R large 512-token runs (v1) | Kaggle T4 |
| `kaggle_v2x_extras.ipynb` | Extra real Philippine news experiments v2x, v2x-b, v3 (all rejected) | Kaggle T4 |
| `kaggle_e5_large_finetune.ipynb` | Fine-tuned multilingual E5 large comparison (rejected) | Kaggle T4 |
| `mining.ipynb` | LDA topics and k-means clusters of fake training articles, per language | VS Code |
| `calibration.ipynb` | Calibration of the final model on validation sets (Brier, ECE, Platt check) | VS Code, RTX 3050 |
| `fil_unseen_test_v2.ipynb` | Hand-collected Filipino set check (dropped: inconsistent set; locked half never scored) | VS Code |

Rules used everywhere: random_state = 42; splits saved once; models chosen on validation only; locked test sets scored once.
