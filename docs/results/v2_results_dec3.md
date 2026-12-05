# Dec 3, 2026: PFNC fix runs (v2, v2x, v3) and final v2 test

All scores are macro F1. Fold-1 validation unless marked "final test". XLM-R large, 512 tokens, 2 epochs, Kaggle T4.

## Why
v1 final test (Cell Z, Dec 3, scored once, stays reported as the original result):
ISOT 0.999, Filipino 0.955, WELFake 0.807, misinfo-general locked outlets 0.769,
PFNC all 0.297 (without Adobo 0.205). Real PH mainstream sites called real about 5%.

## Rules set before results
- Guard rails: Filipino >= 0.932, ISOT >= 0.973 (v3: loosened to 0.90 / 0.90 by Ezra before v3 ran)
- Unseen kept (v2, v2x): WELFake >= 0.807, held-out outlets >= 0.786 (within 0.01 of v1)
- v3: WELFake >= 0.797, held-out >= 0.773 (within 0.01 of v2 at 0.1); real GMA + Mirror called real >= 0.80
- v2x: also held-out real PH outlets called real >= 0.80

PFNC split for v2 (Ezra's choice): by article, 60/20/20 stratified by site, seed 42, Adobo Chronicles included
(satire = fake), cap 1,000 per site in train. Files: pfnc_v2_article_split.csv, pfnc_v2_val.csv, pfnc_v2_test_LOCKED.csv.

## Fold-1 runs
| Run | PFNC weight | Extra data | Filipino | ISOT | WELFake | Held-out | PFNC val | Real PH called real | Result |
|---|---|---|---|---|---|---|---|---|---|
| v2 | 0.2 | none | 0.975 | 0.999 | 0.794 | 0.778 | 0.980 | - | fail (unseen) |
| v2 | 0.1 | none | 0.973 | 1.000 | 0.807 | 0.783 | 0.973 | - | fail by 0.003 (held-out) |
| v2 | 0.05 | none | 0.944 | 1.000 | 0.792 | 0.785 | 0.972 | - | fail (unseen) |
| v2x | 0.2 | BalitaNLP 0.25 + CC-News PH | 0.891 | 0.999 | 0.811 | 0.780 | 0.976 | GMA/Mirror 0.972, Rappler 0.883 | fail (Filipino, held-out) |
| v2x-b | 0.1 | CC-News PH only | 0.952 | 1.000 | 0.797 | 0.774 | 0.979 | GMA/Mirror 0.672, Rappler 0.998 | fail (unseen, real check) |
| v3 | 0.1 | BalitaNLP 0.10 | 0.910 | 1.000 | 0.796 | 0.768 | 0.973 | GMA/Mirror 0.964, Rappler 0.893 | fail (unseen) |

Reading: the PFNC weight is not a reliable lever (WELFake/held-out move within ~0.01 noise). Real tabloid Filipino news
(BalitaNLP) fixes real-news errors but hurts Filipino fake detection, because many Fake News Filipino fakes are
tabloid-style (and some are copies of real tabloid articles).

## Decision
Ezra chose v2 at PF_SHARE 0.1 as FINAL (decision card, Dec 3), knowing it misses the pre-set held-out rule
by 0.003 on validation. Disclose this in the paper. Model: final_v2_xlmr_large_512_pfnc (V2F cell).
Final-fit validation: WELFake 0.809, held-out 0.785, PFNC val 0.974.

## Final test of v2 (Z-v2, scored once)
| Test | n | v1 | v2 |
|---|---|---|---|
| ISOT test | 3,850 | 0.999 | 0.999 |
| Filipino test | 601 | 0.955 | 0.975 |
| WELFake test | 11,994 | 0.807 | 0.808 |
| misinfo-general locked outlets | 8,498 | 0.769 | 0.772 |
| PFNC (v1: all PFNC; v2: by-article test) | 4,480 | 0.297 | 0.972 |
| PFNC without Adobo | 3,677 | 0.205 | 0.955 |

v2 PFNC real sites called real: Inquirer 0.983, Manila Bulletin 0.935, Manila Times 0.997.
Small fake sites: Hot News Philippines 0.667 (n 9), Pilipinas Online Updates 0.750 (n 12), News Media PH 0.862 (n 29).
By detected language: English 0.977 (n 4,284), Taglish 0.948 (n 173), Filipino 0.783 (n 23).

## Real-only check of final v2 (report only, no rule)
Real articles called real: GMA 0.900, Pilipino Mirror 0.152, Rappler 0.921.
=> Named limitation: real Filipino TABLOID news is often marked fake.

## Paper disclosures
- v1 Cell Z stays reported as the original final result.
- v2's test sets were already scored once by v1.
- PFNC test is by article: its sites were also in training, so it is not an unseen-outlet test.
- v2 misses the pre-set held-out rule by 0.003 (validation); v3 used looser guard rails (0.90).
- v2x, v2x-b, v3 = tested fixes that failed their rules.
- Tell the professor about the design change (PFNC moved into training).
