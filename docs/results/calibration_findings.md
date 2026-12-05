# Calibration check of the final v2 model (validation sets only)

Run by Ezra on Dec 5, 2026 with `labs/calibration/calibration.ipynb` (cells C0-C3), RTX 3050, final model `final_v2_xlmr_large_512_pfnc`, raw text, 512 tokens, cut-off 0.5.
Output files: `G:\My Drive\Final Project\members\perf\calibration\`.
Sanity check passed: macro F1 at 0.5 reproduces the reported validation scores (ISOT val 1.000, WELFake val 0.809, misinfo-general held-out 0.785, PFNC v2 val 0.974).
No Fake News Filipino validation set exists for the final model (it trained on all of FNF train), so Filipino is only the 21 Filipino + 187 Taglish articles inside the validation sets. Too few for a firm Filipino result.

## 1. Calibration per validation set (raw model)

| Set | n | Brier | ECE | Mean confidence | Accuracy |
|---|---|---|---|---|---|
| ISOT validation (English) | 3,850 | 0.0002 | 0.0009 | 0.999 | 1.000 |
| PFNC v2 validation | 4,479 | 0.0188 | 0.0159 | 0.989 | 0.976 |
| WELFake validation half (English) | 11,994 | 0.1480 | 0.1275 | 0.933 | 0.810 |
| misinfo-general held-out outlets (English) | 6,880 | 0.1754 | 0.1405 | 0.928 | 0.789 |

Per detected language (all sets together): English n 26,995, Brier 0.113, ECE 0.094, confidence 0.950 vs accuracy 0.859. Taglish n 187, Brier 0.069, ECE 0.062, 0.971 vs 0.914. Filipino n 21, Brier 0.271, ECE 0.287, 0.979 vs 0.714 (only 21 articles).

## 2. How often it is right at each confidence level

| Shown confidence | ISOT val | PFNC val | WELFake val | misinfo-general | Articles (all) |
|---|---|---|---|---|---|
| 50-60% | - | 0.414 | 0.522 | 0.558 | 751 |
| 60-70% | 0.500 | 0.583 | 0.517 | 0.517 | 837 |
| 70-80% | - | 0.600 | 0.484 | 0.628 | 1,003 |
| 80-90% | 1.000 | 0.750 | 0.544 | 0.647 | 1,588 |
| 90-95% | 1.000 | 0.717 | 0.628 | 0.733 | 1,492 |
| 95-99% | 1.000 | 0.913 | 0.808 | 0.831 | 4,065 |
| 99-100% | 1.000 | 0.994 | 0.955 | 0.866 | 17,467 |

64% of all validation articles get 99%+ confidence.

## 3. Platt scaling (fit on all 4 sets pooled, each set weighted equally; 5-fold CV)

| Set | Brier raw | Brier Platt | ECE raw | ECE Platt |
|---|---|---|---|---|
| ISOT validation | 0.0002 | 0.0010 | 0.0009 | 0.0244 |
| WELFake validation | 0.1480 | 0.1245 | 0.1275 | 0.0573 |
| misinfo-general held-out | 0.1754 | 0.1586 | 0.1405 | 0.0597 |
| PFNC v2 validation | 0.0188 | 0.0178 | 0.0159 | 0.0321 |

Fitted: P(fake) = 1 / (1 + exp(-(0.483 * logit(p) - 0.229))).
Pre-set rule (lower Brier on both unseen sets, no other set worse by more than 0.002): MET. The notebook saved `calibrator_platt_v2.joblib`.

Problem found after the run (not foreseen when the rule was set): the calibrator maps raw 0.5 to 0.443. Raw 0.5 to 0.616 is labeled FAKE but would show 44-50% FAKE on the website. That is 451 of 27,203 validation articles (1.7%). Fixing it by labeling on the calibrated scale moves the cut-off to raw 0.616, which changes decisions and makes the locked-test scores (scored at 0.5) no longer describe the site. The calibrator also makes the familiar sources less well calibrated (ISOT ECE 0.001 to 0.024, PFNC 0.016 to 0.032). Decision (Ezra, Dec 5): NOT deployed. The website keeps the raw percentage and cut-off 0.5, plus a note that high percentages on new sources are overconfident.

## 4. Findings (plain words)

1. On familiar sources the percentage can be trusted: ISOT and PFNC validation results shown at 99%+ were right 99.4-100% of the time (ECE 0.001 and 0.016).
2. On unseen English sources the model is overconfident: 93% sure on average but right 79-81% of the time (ECE 0.13 and 0.14). Results shown at 99%+ were right 95.5% (WELFake) and 86.6% (misinfo-general) of the time.
3. Below 90% confidence on unseen sources, the model is close to a coin flip (48-65% right).
4. Platt scaling halves the calibration error on unseen sources (ECE 0.13 to 0.06, 0.14 to 0.06) but shifts the effective cut-off and hurts familiar sources slightly.
5. Filipino calibration could not be measured reliably (21 Filipino articles in validation). The hand-collected Filipino set can answer this.

## 5. Paper text draft (Results: Calibration)

We checked whether the model's probability of FAKE matches how often it is right, using the validation sets only (ISOT validation, the WELFake validation half, the misinfo-general held-out validation outlets and the PFNC v2 validation split; 27,203 articles). On sources seen in training, the model is well calibrated: the expected calibration error (ECE) is 0.001 on ISOT and 0.016 on PFNC, and predictions made with at least 99% confidence were correct 99.4% to 100% of the time. On English outlets never seen in training, the model is overconfident: its average confidence is 93%, but it is correct 79% (misinfo-general) to 81% (WELFake) of the time (ECE 0.14 and 0.13), and its 99%-plus predictions are correct 86.6% and 95.5% of the time. Platt scaling, fitted on the pooled validation sets and evaluated with 5-fold cross-validation, lowered the Brier score on both unseen-source sets (0.148 to 0.125 and 0.175 to 0.159) and roughly halved their ECE, meeting the rule we set before the run. We did not deploy the calibrator: it maps a raw probability of 0.5 to 0.44, so 1.7% of validation articles would be labeled FAKE while showing under 50%, and moving the cut-off to fix this would change the decisions scored on the locked test sets. The website keeps the raw probability and states that it is overconfident on unfamiliar sources. Filipino calibration could not be measured reliably, because only 21 validation articles were detected as Filipino.
