# Labs 1–3: Final Results (for the Chapters 1–3 update)

All numbers are real outputs from Ezra's Colab runs on 2026-11-10/11, after the Fake News Filipino label flip (file 0 = fake, 1 = real, loaded as 1 = fake). Older no-flip numbers are superseded.

## Data (after cleaning)
- ISOT: 44,898 raw → 38,497 (17,334 fake / 21,163 real). Split 80/10/10: train 30,797, validation 3,850, test 3,850.
- Fake News Filipino: 3,206 raw (1,603 / 1,603) → 3,005 (1,496 fake / 1,509 real). Test 601 (299 fake / 302 real); train 2,404 (1,197 / 1,207), 5-fold CV.
- Combined train: 33,201 (30,797 English, 2,404 Filipino); language weights give each language equal total weight.
- PFNC (external test only): 22,458 raw → 22,396 (7,594 fake / 14,802 real). Labels by website.
- Median words, fake vs real: ISOT 377 vs 363; Filipino 83.5 vs 222 (fake SHORT); PFNC 205 vs 363 (fake short).

## Lab 1 (untuned, test macro F1: ISOT / Filipino / PFNC)
- Naive Bayes 0.927 / 0.851 / 0.642
- Logistic Regression 0.971 / 0.952 / 0.664 (selected for interpretability)
- Linear SVM 0.985 / 0.952 / 0.683
- Majority-class reference: 0.355 / 0.334 / 0.398 (PFNC accuracy 0.661)
- 5-fold CV LR: English 0.975, Filipino 0.941
- PFNC per site (LR), share correct: Adobo Chronicles 63.3%, Pinoytrending 16.0%, GRPundit 88.6%, Get Real Philippines 70.9%, Duterte Daily Stories 14.9%, Thinking Pinoy 59.5%, Pinoy News Blogger 80.7%, News Media PH 36.6%, Pilipinas Online Updates 10.0%, Hot News Philippines 43.2%; real: Inquirer 79.5%, Manila Bulletin 63.3%, Manila Times 82.2%. Without Adobo: LR macro F1 0.607.
- Top LR words: English fake = just, read, watch, breaking, gop, obama, hillary; English real = said, told, weekdays, spokesman. Filipino fake = sinabi, dakong, noong, upang, kabilang; Filipino real = daw, umano, po, kababayan, netizens, duterte, pangulong.

## Lab 2 (5-fold validation macro F1: Filipino CV / ISOT validation)
- Baseline LR + TF-IDF: 0.941 / 0.975
- LR + Bag-of-Words 0.929 / 0.976; NB + BoW 0.799 / 0.921; NB + TF-IDF 0.868 / 0.936 → keep TF-IDF.
- NER (spaCy EN, calamanCy FIL; rates per 100 words, first 1,500 chars): NER only 0.427 / 0.679 (below chance on Filipino: place cue reversed across languages); TF-IDF + NER 0.937 / 0.974 → NER dropped.
- Balancing: none 0.915 / 0.979; downsample English 0.934 / 0.950; weights (baseline) best.
- Style words removed (25 words): 0.931 / 0.963.
- Chi-square: vocabulary 60,516; top 5k 0.915 / 0.969; 20k 0.941 / 0.973; 50k 0.943 / 0.975 → no selection.
- GridSearchCV (C 0.5–10 × min_df 2/5, same folds, score = mean of per-language macro F1): best C = 10, min_df = 2 (ISOT val 0.983, Filipino 0.943).
- Final test macro F1 (ISOT / Filipino / PFNC): Lab 1 C=1 0.971 / 0.952 / 0.664; tuned C=10 0.982 / 0.953 / 0.666; tuned without style words 0.973 / 0.933 / 0.621.

## Lab 3 (tuned model)
- SHAP (LinearExplainer): on PFNC "duterte" is the strongest push toward REAL (to about −4.7); rodrigo, president, philippine, weekdays, said also → real; just, mr → fake.
- Most confident misses in all three test sets are fake articles about Duterte (PFNC top 5 at P(fake) = 0.000, incl. Adobo satire).
- LIME: false alarms on a Filipino fire report (time/place words → fake) and a Manila Bulletin sports article with informal quotes (like, just, got → fake).
- Errors: ISOT 70/3,850 (1.8%); Filipino 28/601 (4.7%); PFNC 6,643/22,396 (29.7%; 3,175 false alarms, 3,468 misses).
- Length: PFNC error 46.4% (<100 words), 40.6% (100–199), 28.1%, 20.1% (400–799), 25.5% (800+); ISOT 1–3%; Filipino 3.5–6.8%. No length shortcut found.
- About 1,500 PFNC fake articles get P(fake) < 0.05 (confident misses).
- Language check (decided detector: Filipino function-word share; English < 3%, Taglish 3–15%, Filipino ≥ 15%): PFNC Filipino 123 articles, 92.7% fake, 14.6% predicted fake, accuracy 20.3%; Taglish 883, 64.1% fake, 15.4% predicted fake, accuracy 42.5%; English 21,390, accuracy 71.8%.
- Latency: 1.38 ms per article (302 words), 0.382 ms per article in a batch of 1,000; model 1.8 MB (saved L3.7 output).
- L3.8 near-duplicates (cosine >= 0.90 to a same-language train article): ISOT test 57/3,850 (1.5%), macro F1 0.982 -> 0.981 without them; Filipino test 1/601, 0.953 -> 0.953. Not a source of inflation.

- L3.9 headline prefixes (WATCH:/BREAKING: etc.): ISOT train 1,264 fake / 0 real, ISOT test 145/0, Filipino train 0/1, PFNC 333/2. Retrained without them: identical scores (macro F1 ISOT 0.982, FIL 0.953, PFNC 0.666; fake F1 0.980/0.953/0.554). Not a shortcut the score relies on.
- 2.8b raw Filipino leak lines (before cleaning, 3,206 rows): Source: 0 fake / 1,002 real; Basahin 0 / 283; capitalized Panoorin 1 / 159.
