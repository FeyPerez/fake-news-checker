# Performance experiments: real results (Part B of Labs_1-3_and_Improvements.ipynb)

Only numbers from Ezra's pasted outputs. Validation only. The locked tests are untouched.

## Targets (fixed before any fix results)
- Guard rail: ISOT val and Filipino CV may drop by at most 0.01 macro F1 (Ezra, Nov 24).
- Unseen-source target: macro F1 >= 0.80 on WELFake validation AND on the misinfo-general held-out outlets. It is checked on the locked tests in Cell Z (Ezra, Nov 29). Baseline: 0.558 / 0.505.

## Nov 29, 2026 (VS Code, Ezra's PC)
| Cell | Model / step | Filipino CV macro F1 (sd) | Filipino fake F1 | ISOT val macro F1 | ISOT val fake F1 | WELFake val macro F1 | NELA held-out outlets macro F1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P0/P1/P1b | Baseline tuned LR (C=10, min_df=2) | 0.942 (0.014) | 0.942 | 0.983 | 0.982 | 0.558 (0.001) | 0.505 (0.001) |

| P8 | + misinfo-general train outlets (ISOT = NELA weight within English, C=10) | 0.926 (0.006) | | 0.967 | | 0.709 | 0.726 |

| P8b | NELA share 0.25 of English, C=3 (**chosen: best mean of the two other-source scores that passes the guard rail**) | 0.938 | | 0.977 | | 0.694 | 0.692 |

| P8c | P8b + leak cleaning of the NELA texts (482 outlet names, boilerplate, ISOT patterns) | 0.938 | | 0.977 | | 0.694 | 0.690 |
| P8c-4 | P8c + ISOT real-side artifact strip (Reporting/Editing by, factbox, EDT, weekdays) | 0.935 | | 0.973 | | 0.693 | 0.686 |

- **P8c:** cleaned splits are train 36,079 articles / 261 outlets, val 6,880 / 56, locked test 8,498 / 57. Six names were kept as common words: breitbart, cnn, msnbc, politico, reason, vice. The baseline on the cleaned validation is unchanged (.942/.983/.558/.505). P8c passes the guard rail (other-source mean .692). P8c-4 fails it (.690). Cleaning did not lift the other-source scores: **LR plateaus near 0.69**.
- **Top words after P8c:** FAKE = obama, read, watch, hillary, dakong, gop, breitbart, just, america, sinabi, breaking, isis, rep, stated, com. REAL = said, daw, duterte, umano, weekdays, po, factbox, told, edited. Politicians' names still dominate, so name masking (P4) on top of P8d is worth a row.

| A3b pilot | XLM-R base, **fold 1 only**, 1 epoch, English capped at 5k (ISOT+NELA), NELA share 0.25, max 256 tokens | 0.877 (fold 1) | | 0.996 | | 0.746 | 0.652 |

- **A3b pilot (RTX 3050 4 GB):** 6,923 training rows, 433 steps. It took **329 min** (about 45 s per step), probably because the optimizer states spilled out of the 4 GB of GPU memory. Evaluation took about 4 min. It is a pilot, not a tuned run, so it can't pass or fail yet. Compared with LR P8d: WELFake is higher (.746 vs .694), held-out outlets lower (.652 vs .692), Filipino lower. Filipino must be compared with the baseline's **fold-1** score, not the 5-fold mean. Next try: frozen word embeddings (freeze_emb), or a Colab/Kaggle T4.

| A3b pilot (8-bit AdamW) | Same as the A3b pilot, but optim="adamw_bnb_8bit" (Nov 30) | 0.873 (fold 1) | | 0.996 | | 0.754 | 0.636 |

- **8-bit AdamW** brought it to 11.7 min (1.6 s per step, down from 45 s), with nearly the same scores. Next: A3c, XLM-R base with English capped at 15k, 3 epochs, fold 1 (about 85 min). It is compared with nela_clean LR **on fold 1**.

| A3c | XLM-R base, 8-bit AdamW, 3 epochs, English capped at 15k, NELA share 0.25, max 256 tokens, **fold 1** | 0.942 (fold 1) | 0.94 | 1.000 | | 0.786 | 0.744 |
| (same fold) | Best LR (nela_clean), fold 1 | 0.923 | | 0.977 | | 0.690 | 0.685 |

- **A3c is the best model so far.** Its mean other-source score is 0.765, against 0.688 for LR on the same fold, and it passes the guard rails against same-fold LR. It is still below the 0.80 target. Training took 78.7 min (3,174 steps) on the 4 GB laptop. **Caveats:**
  - It was selected on one Filipino fold (about 480 articles).
  - ISOT 1.000 means XLM-R separates ISOT perfectly, which is consistent with ISOT's style cues. Check LIME explanations for source/style words before trusting it.
- **Next:** A3d, a validation-only cut-off scan on fold 1. Then A3e: all English rows, NELA share 0.5, 2 epochs (about 3.5 h).

| A3e | XLM-R base, all English (68,799 rows), NELA share 0.5, 2 epochs, fold 1 (237 min) | 0.891 (fold 1) | | 1.000 | | 0.768 | 0.762 |

- **A3e fails the guard rail** on Filipino (0.891 < 0.932). Its other-source mean (0.765) is the same as A3c's, so it is not kept, and **A3c stays best**. Next: A5b, mDeBERTa-v3-base with the A3c setup. XLM-R large only on Colab, if Ezra chooses it.

| A5b | mDeBERTa-v3-base, A3c setup (8-bit AdamW, English capped at 15k, NELA 0.25, 3 epochs), fold 1 (98.7 min) | 0.958 (fold 1) | | 1.000 | | 0.780 | 0.765 |

- **A5b is the new best, by a small margin.** Its mean other-source score is 0.773, against A3c's 0.765. It passes the guard rail and is still below the 0.80 target. The difference rests on one Filipino fold and one run, so treat it as a tie unless a second check agrees.

| A4 pilot | XLM-R large, 1 epoch, English capped at 5k, fold 1 (Colab T4) | 0.896 (fold 1) | | 0.995 | | 0.778 | 0.702 |
| **A4 (b)** | XLM-R large, 2 epochs, English capped at 15k, default language weights (no NELA share), fold 1 | **0.946** (fold 1) | | **1.000** | | **0.804** | **0.781** |
| A4 3ep | XLM-R large, 3 epochs, NELA share 0.25, fold 1 | 0.946 (fold 1) | | 0.999 | | 0.791 | 0.776 |

- **A4 (b) is the new best.** Its mean other-source score is 0.793, against A5b's 0.773. It passes the guard rail. WELFake validation clears the 0.80 target; the held-out outlets (0.781) do not yet. The target is judged only on the locked tests in Cell Z. **Caveats:**
  - Selection rests on one Filipino fold and one run per setting.
  - XLM-R large is about 560M parameters, so its CPU latency and memory on the website host must be measured (A6, int8) before it can replace LR.
- Colab needed `scikit-learn==1.9.1` to load the tuned model saved on the laptop.
- **Next:** A4c, which is (b) with max_len 512 (batch 2 x accumulation 16).

**P9: combined features (professor's required candidate)**, 5 folds, NELA share 0.25, LR reference (nela_clean) 0.938 / 0.977 / 0.694 / 0.690:

| P9 setting | Filipino | ISOT | WELFake | Held-out outlets | Guard rail |
| --- | --- | --- | --- | --- | --- |
| TF-IDF + BoW, C=3 | 0.923 | 0.982 | 0.719 | 0.709 | FAIL |
| TF-IDF + NER, C=3 | 0.936 | 0.978 | 0.696 | 0.693 | pass (+0.003 mean over LR ref) |
| TF-IDF + BoW + NER, C=3 | 0.925 | 0.981 | 0.717 | 0.709 | FAIL |
| TF-IDF + BoW + NER, C=1 | 0.925 | 0.984 | 0.727 | 0.699 | FAIL |
| TF-IDF + BoW + NER, linear SVM C=1 | 0.898 | 0.973 | 0.700 | 0.705 | FAIL |

- The full BoW + TF-IDF + NER combination fails the Filipino guard rail. Only TF-IDF + NER passes, and only by +0.003, which is within noise. Speed is 3.1 ms per article including NER. **Reported as required; not the winner.**
- Ezra hit the Colab GPU limit. Kaggle is suggested for the final XLM-R large retrain.

**Embeddings (P5/A2)** all fail the Filipino guard rail. The best is e5-large C=10: 0.893 / 0.964 / 0.772 / 0.683.
- **P5c: e5-large + TF-IDF + NER, C=1.** 5 folds: 0.940 / 0.995 / 0.809 / 0.766, which passes. Fold 1: 0.929 / 0.995 / 0.809 / 0.765, mean 0.787, below XLM-R large's 0.793. P5d (adding BoW) fails the guard rail (Filipino 0.927).

## FROZEN CANDIDATE (Dec 1)
- **XLM-R large**, A4 (b) setup. It was retrained on all training data on Kaggle (2x T4, effective batch 64, 102 min) and saved to `Final Project/members/perf/final_xlmr_large`.
- Validation sanity check after the retrain: WELFake 0.796, held-out outlets 0.786. These are close to the selection run. Note that the batch size differs from the selection run (64 vs 32).
- **Replaced (Dec 1) by A4c, XLM-R large with max_len 512.** Kaggle, 1 GPU, fold 1, 2 epochs, English capped at 15k, default weights, batch 2 x accumulation 16. Scores: Filipino 0.954, ISOT 0.999, WELFake 0.817, held-out outlets 0.796. Its other-source mean (0.807) beats the 256-token model's 0.793, under the rule set before this run. The final 512 model was retrained on all training data and saved as `final_xlmr_large_512`.
- **Last candidates (fold 1). Neither beats it:**
  - Fine-tuned multilingual-e5-large at 512 tokens: 0.977 / 0.999 / 0.808 / 0.776, other-source mean 0.792.
  - XLM-R large at 512 tokens with 3 epochs: 0.969 / 0.999 / 0.814 / 0.793, mean 0.803.
- **Candidate search closed.** The final model is XLM-R large, 512 tokens, 2 epochs (`final_xlmr_large_512`). Next: Cell Z, run once, on the laptop.

## CELL Z: final test, run once (Dec 3, XLM-R large 512, cut-off 0.5)
| Test set | Macro F1 | Reference |
| --- | --- | --- |
| ISOT test | 0.999 | Lab 2 LR 0.982 |
| Filipino test | 0.955 | Lab 2 LR 0.953 |
| WELFake locked test | **0.807** | target 0.80: **met** |
| misinfo-general locked outlets | **0.769** | target 0.80: **not met** |
| PFNC (all) | **0.297** | Lab 2 LR 0.666: **much worse** |
| PFNC without Adobo Chronicles | 0.205 | |

- PFNC accuracy on real sites: Inquirer 0.052, Manila Bulletin 0.043, Manila Times 0.066. Fake sites: 0.47–0.99.
- **Reading:** the model calls almost all Philippine mainstream English news fake. Neither training nor validation contained any real Philippine English news, so selection could not see this failure. Generalization improved on US/Western outlets (WELFake +0.25 over the LR baseline's validation score) but broke on Philippine English news. This is the central finding for research question 3. The tests are now used, so **no model change is scored on them again**.

## v2 FINAL MODEL (Ezra's decision, Dec 3): XLM-R large 512 + PFNC training articles
- Change: PFNC articles were added to training with a **by-article split** (PF_SHARE 0.1). This reverses the earlier rule that PFNC is never used for training; Ezra made the call after v1's Cell Z.
- Final test, run once: ISOT 0.999, Filipino 0.975, **PFNC v2 test 0.972** (without Adobo 0.955), WELFake 0.808, misinfo-general locked outlets 0.772.
- **How to report it honestly:**
  - v1's Cell Z (PFNC 0.297) stays the answer to research question 3, since PFNC was unseen then.
  - v2's PFNC score is **in-distribution**. The same websites appear in training and test, so it can rest on site style, the same way ISOT 0.999 does. It does not show transfer to new Philippine outlets.
  - A **site-held-out** PFNC split (train on some sites, test on others) would measure that. Otherwise, the hand-collected Filipino set is the only new-outlet check.
- v3 (a small BalitaNLP share) is running. v2 vs v3 will be chosen on the hand-collected validation half.

**P8b grid** (NELA share of English / C: Filipino, ISOT, WELFake, held-out outlets, mean of the two other-source scores). Guard rail: Filipino >= 0.932, ISOT >= 0.973.
- 0.25/1: .939 .973 .691 .663 .677. **Fails by rounding** (ISOT just under 0.973).
- 0.25/3: .938 .977 .694 .692 .693. **Passes; chosen.**
- 0.25/10: .930 .978 .691 .711 .701. Fails (Filipino).
- 0.25/30: .925 .977 .680 .719 .700. Fails (Filipino).
- 0.5/1: .936 .964 .724 .702 .713. Fails (ISOT).
- 0.5/3: .931 .968 .718 .721 .720. Best mean, fails (Filipino, ISOT).
- 0.5/10: .926 .967 .709 .726 .718. Fails.
- 0.5/30: .924 .966 .697 .726 .712. Fails.
- **Reading:** more NELA lifts the other-source scores, but it costs ISOT and Filipino. The chosen setting is still far below the 0.80 target (0.694 / 0.692). P8c (leak cleaning) runs next on 0.25/C=3.

- **P8 fails the guard rail:** Filipino and ISOT each fell 0.016, more than the 0.01 allowed. It raised both other-source scores by about 0.15–0.22. The top FAKE words include reuters, bloomberg, breitbart, com, donate, read, watch, which are outlet names and boilerplate, so this is a **leak to fix**. The REAL side still shows ISOT Reuters artifacts (edited, factbox, edt, weekdays). P8b, a grid over NELA share {0.25, 0.5} x C {1, 3, 10, 30}, is running.
- **P1 WELFake:** 72,134 rows, no publisher column, so it is external-dataset validation. 0 = real, 1 = fake. After removing ISOT/PFNC copies, 72,095 rows became 23,988. Validation has 11,994 rows (6,779 real / 5,215 fake); the locked test is the same size.
- **P1b misinfo-general 2022:** MBFC label check is OK (bbc/npr/reuters = real; breitbart/infowars/naturalnews = fake). Article counts and the outlet split are still missing because the output was truncated.
- **Reading:** the baseline is close to chance on both other-source sets (0.558 and 0.505). It is near-perfect only on data from its own sources (ISOT 0.983, Filipino 0.942). This supports the outlet-style shortcut hypothesis. It also makes the two other-source sets the scores that matter for choosing fixes.
