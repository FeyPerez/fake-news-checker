# Timing test on the real model

Model: v2-xlmr-large-512-pfnc. 19 texts, each sent 3 times (median shown). Round trip: median 35 ms, max 46 ms. Under 1 second: 19 of 19. Language as expected: 19 of 19.

| id | words | label | p_fake | language | language_ok | warnings | model_ms | round_trip_ms |
|---|---|---|---|---|---|---|---|---|
| EN-short-1 | 7 | fake | 0.7437 | English | yes | 1 | 29.5 | 31.5 |
| EN-short-2 | 7 | real | 0.3246 | English | yes | 1 | 31.8 | 33.8 |
| EN-long-1 | 43 | real | 0.0017 | English | yes | 0 | 28.1 | 34.5 |
| EN-long-2 | 39 | real | 0.0032 | English | yes | 0 | 31.4 | 40.5 |
| EN-long-3 | 34 | real | 0.0141 | English | yes | 0 | 33.9 | 36.3 |
| EN-long-4 | 39 | real | 0.006 | English | yes | 0 | 32.2 | 34.6 |
| EN-long-5 | 39 | real | 0.038 | English | yes | 0 | 30.2 | 33.2 |
| FIL-short-1 | 6 | fake | 0.9974 | Filipino | yes | 2 | 30.6 | 32.8 |
| FIL-short-2 | 8 | fake | 0.9957 | Filipino | yes | 2 | 37.2 | 43.7 |
| FIL-long-1 | 34 | fake | 0.999 | Filipino | yes | 1 | 29.3 | 31.5 |
| FIL-long-2 | 35 | fake | 0.9987 | Filipino | yes | 1 | 29.7 | 44.0 |
| FIL-long-3 | 36 | fake | 0.9987 | Filipino | yes | 1 | 28.5 | 33.0 |
| TAG-long-1 | 41 | fake | 0.9929 | Taglish | yes | 2 | 28.3 | 46.0 |
| TAG-long-2 | 47 | fake | 0.9982 | Taglish | yes | 2 | 29.8 | 33.4 |
| TAG-long-3 | 43 | fake | 0.8827 | English | yes | 0 | 27.5 | 34.5 |
| EDGE-numbers | 2 | fake | 0.9209 | English | yes | 1 | 36.3 | 38.5 |
| EDGE-caps | 36 | fake | 0.9276 | English | yes | 0 | 43.1 | 45.6 |
| EDGE-one-word | 1 | fake | 0.9476 | English | yes | 1 | 36.0 | 38.2 |
| EDGE-punctuation-heavy | 34 | real | 0.2058 | English | yes | 0 | 34.7 | 37.9 |
