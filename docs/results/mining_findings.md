# Topic modeling and clustering results (fake training articles)

Run by Ezra on Dec 5, 2026 with `labs/mining/mining.ipynb` (cells M1-M4; the same code is in `labs/mining_cells.md`).
Data: fake articles (label 1) from the locked TRAINING splits only. English = ISOT train (13,867 fake articles), Filipino = Fake News Filipino train (1,197 fake articles).
Output files: `G:\My Drive\Final Project\members\perf\mining\` (CSVs + 4 charts).

## 1. Every k we tried

| Method | Language | k tried and score | Chosen |
|---|---|---|---|
| LDA (UMass coherence, closer to 0 = better) | English | 5: -56.2, 8: -63.7, 10: -71.3 | k = 5 |
| LDA | Filipino | 5: -89.3, 8: -91.6, 10: -95.2 | k = 5 |
| k-means (cosine silhouette, higher = better) | English | 3: 0.0039, 4: 0.0038, 5: 0.0081, 6: 0.0086, 7: 0.0087, 8: 0.0085 | k = 7 |
| k-means | Filipino | 3: 0.0106, 4: 0.0142, 5: 0.0142, 6: 0.0162, 7: 0.0154, 8: 0.0162 | k = 6 (tied with 8; the smaller k is kept) |

Notes for the paper:
- UMass picked the smallest k we tried in both languages. UMass coherence tends to favor fewer topics, so k = 5 is a choice at the edge of the range we tried.
- All silhouette scores are close to 0 (at most 0.016). The clusters overlap heavily: they are a rough grouping of the articles, not clearly separate groups. The differences between k = 6, 7 and 8 are too small to matter.

## 2. LDA topics (named)

**English (k = 5)**

| Topic | Name | Top words | Share |
|---|---|---|---|
| 4 | Trump, Obama and political commentary | president, donald, like, obama, know, don, going, time, think, republicans | 34.2% |
| 5 | Police, race and gun violence | police, black, white, video, man, gun, like, school, told, year | 21.3% |
| 2 | 2016 election campaign | clinton, hillary, campaign, republican, party, election, donald, vote, president, sanders | 16.8% |
| 1 | Russia investigation, FBI and the media | clinton, russia, news, hillary, president, fbi, russian, media, house, investigation | 15.1% |
| 3 | Government, law and the courts | state, law, government, states, federal, court, year, years, united, new | 12.6% |

**Filipino (k = 5)**

| Topic | Name | Top words | Share |
|---|---|---|---|
| 5 | Crime and police reports | city, kasi, police, sina, suspek, wala, nga, nag, biktima, bahay | 29.1% |
| 2 | Government cases and officials | sinabi, kaso, matapos, enero, city, national, kabilang, region, dating, taon | 21.9% |
| 1 | Famous people and religion (Pacquiao, the Pope) | pang, pag, sinabi, mas, papa, ngunit, pacquiao, buhay, ilang, pope | 18.0% |
| 3 | National sports bodies and officials | bansa, sinabi, taon, philippine, national, president, poc, opisyal, secretary, committee | 16.5% |
| 4 | Games and scores | puntos, panalo, laro, matapos, unang, team, university, koponan, coach, games | 14.5% |

## 3. k-means clusters (named)

**English (k = 7)**

| Cluster | Name | Top words | Share |
|---|---|---|---|
| 6 | Trump, Clinton and Obama (general) | donald, president, hillary, like, clinton, white, know, watch, news, obama | 37.2% |
| 3 | Police, guns and schools | police, black, gun, officers, man, school, law, year, students, shooting | 16.7% |
| 4 | Elections and the Republican Party | republican, party, vote, clinton, cruz, election, hillary, republicans, gop, donald | 14.0% |
| 5 | Islam, terrorism and foreign policy | obama, muslim, president, united, states, world, america, war, isis, country | 11.5% |
| 1 | Health care, taxes and the budget | health, tax, care, money, republicans, million, obamacare, government, federal, pay | 11.0% |
| 2 | Russia probe, FBI and Clinton emails | russia, russian, fbi, investigation, comey, clinton, intelligence, hillary, information, emails | 9.1% |
| 7 | Radio show promo text (boilerplate, LEAK) | boiler, acr, room, broadcast, join, radio, tune, animals, hesher, alternate | 0.6% (79) |

**Filipino (k = 6)**

| Cluster | Name | Top words | Share |
|---|---|---|---|
| 3 | Government and officials | sinabi, matapos, city, gobyerno, pang, department, secretary, taon, kaso, national | 39.5% |
| 4 | Showbiz and personal stories | anak, pag, nga, kasi, nag, kasama, aktor, wala, ilang, nina | 31.8% |
| 5 | Crime and police reports | suspek, police, biktima, pulisya, barangay, dakong, city, supt, bahay, kinilala | 11.3% |
| 2 | Game results | puntos, panalo, laro, game, season, unang, university, huling, kontra, coach | 9.7% |
| 1 | Sports organizations (POC, PSC, national teams) | sports, philippine, team, poc, games, psc, national, torneo, volleyball, bansa | 6.6% |
| 6 | Earthquake reports (Phivolcs) | lindol, kilometro, intensity, naramdaman, volcanology, seismology, lalim, institute, magnitude, epicenter | 1.1% (13) |

## 4. Do clusters match topics? (% of each cluster's articles by dominant LDA topic)

- English: most clusters have one main topic. Russia probe: 85% in the Russia topic. Police: 79% in the police topic. Elections: 67% in the election topic. Trump/Clinton/Obama: 63% in the commentary topic. Health care and taxes: 51% in the government topic. The exception is Islam, terrorism and foreign policy, which is spread over all 5 topics (15-27% each), because LDA has no foreign-policy topic at k = 5. The radio promo cluster is 100% in the Russia/media topic.
- Filipino: crime (94% crime topic), game results (84% games topic) and sports organizations (52% sports bodies, 39% games) match well. Government is 48% government topic. Showbiz and personal stories are mixed (45% crime topic, 31% famous people topic). The 13 earthquake articles all fall in the crime/city topic, since LDA has no earthquake topic.

## 5. Findings (plain words)

**English**
1. Fake English news in ISOT is about United States politics around the 2016 election: Trump and Obama commentary is the largest topic (34.2%), followed by police and guns (21.3%), the election campaign (16.8%) and the Russia investigation (15.1%).
2. LDA and k-means agree: five of the seven clusters each sit mostly in one LDA topic (51-85%).
3. k-means found one topic LDA missed: Islam, terrorism and foreign policy (11.5% of articles).
4. Leak check: one small cluster (79 articles, 0.6%) is radio show promo text ("Boiler Room", "ACR", "tune in"), not news. This is boilerplate from one fake site. It is a possible shortcut. It is small, and the model is still checked on sources it never saw.

**Filipino**
1. Fake Filipino news covers everyday tabloid subjects, not mainly politics: crime and police reports (29.1% of LDA topics), government and officials, sports results and organizations, showbiz and famous people (Pacquiao, the Pope).
2. Sports is large: two LDA topics (31.0% together) and two clusters (16.3% together).
3. LDA and k-means agree for crime and sports. Showbiz stories are mixed between topics.
4. No boilerplate or site-name cluster was found. The smallest cluster (13 earthquake reports) is real news content, not a leak.
5. This fits the tabloid weak spot on the website: Filipino fakes are written like everyday tabloid news, which is consistent with the model calling some real tabloid articles fake (Pilipino Mirror: 15.2% called real). This is a fit, not a proof.

**Both**
- Fake news topics differ by language: English fakes are national politics, Filipino fakes are crime, sports and showbiz. The model has to learn writing style more than topic, because Filipino fake topics are the same topics as normal news.
- Clustering scores are low (silhouette at most 0.016), so the groups overlap a lot.

## 6. Paper section draft (Results: Topic modeling and clustering)

To see what fake articles talk about, we ran LDA topic modeling and k-means clustering on the fake articles of each training set, separately for English (ISOT, 13,867 articles) and Filipino (Fake News Filipino, 1,197 articles). Test sets were not used. For LDA we tried 5, 8 and 10 topics and kept the number with the best UMass coherence. For k-means on TF-IDF we tried 3 to 8 clusters and kept the number with the best cosine silhouette. In both languages, LDA chose 5 topics, the smallest number we tried. k-means chose 7 clusters for English and 6 for Filipino. All silhouette scores were close to zero (0.004 to 0.016), so the clusters overlap heavily and should be read as a rough grouping.

English fake news is dominated by United States politics around the 2016 election. The largest topic is commentary on Donald Trump and Barack Obama (34.2% of articles), followed by police and gun violence (21.3%), the 2016 campaign (16.8%), the Russia investigation (15.1%), and government and the courts (12.6%). The k-means clusters mostly match these topics: five of seven clusters have 51% to 85% of their articles in one topic. k-means also found a cluster on Islam, terrorism and foreign policy (11.5%) that no LDA topic covers. One small cluster (79 articles, 0.6%) is radio-show promotional text rather than news. This is a possible source-specific shortcut, but it is small.

Filipino fake news covers everyday tabloid subjects rather than national politics: crime and police reports (29.1%), government cases and officials (21.9%), famous people and religion (18.0%), national sports bodies (16.5%), and game results (14.5%). The clusters agree for crime and sports, and add a separate showbiz and personal-stories group (31.8%). No boilerplate or site-name cluster appeared.

The two languages therefore differ: English fakes are about politics, while Filipino fakes are about the same subjects as ordinary tabloid news. This is consistent with a weakness we found in the final model, which called most real articles from one Filipino tabloid fake (Pilipino Mirror, 15.2% called real), and suggests that for Filipino the model must rely on writing style more than on topic.
