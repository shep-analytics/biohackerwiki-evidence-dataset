# Biohacker Wiki Evidence Dataset

A table of 24,048 published human studies across 36 health topics, each with a 1-5 study-design score, exported from the study lists on [Biohacker Wiki](https://biohackerwiki.com).

- Version: 1.1.0
- Data as of: 2026-11-03
- Released: 2026-11-28 (v1.0.0). Corrected: 2026-11-29 (v1.0.1). Participant counts re-extracted: 2026-11-29 (v1.1.0).
- DOI: assigned on Zenodo release. The DOI badge will be added here once it is minted.

## Contents

| File | What it holds |
| --- | --- |
| `studies.csv` | One row per topic x PubMed record: 24,048 rows, 23,165 unique PMIDs. |
| `studies.json` | The same rows as `studies.csv`. `year`, `score`, `n` and `studies_pooled` are numbers, and missing values are `null`. The rows sit under the `rows` key, next to `dataset`, `version` and `data_as_of`. |
| `topics.csv` | One row per topic (36 rows): `topic`, `category`, `biohackerwiki_page`, `biohackerwiki_studies_page`, `pubmed_records_found`, `records_listed`. |
| `build_dataset.py` | The script that produced these files from the wiki's internal table. It is included to show exactly what was done; it reads the internal table, which is not in this repository, so it does not run from a fresh clone. It checks every RCT row listed in `n_corrections.csv` and stops with an error if the built `n` disagrees. |
| `trial_n.py` | The extractor (v4) that reads a trial's total participant count from its abstract; it set `n` for every RCT row not listed in `n_corrections.csv` in v1.1.0. When unsure it returns no value rather than guessing. Its docstring lists every rule. |
| `n_corrections.csv` | The 281 PMIDs (293 rows) whose `n` was set by hand and overrides the extractor: 203 corrected in v1.0.1 and 78 added in v1.1.0. Columns: `pmid`, `old_n` (the v1.0.0 value), `new_n` (blank when the abstract states no participant total), `old_score` (v1.0.0), `new_score` (current), `basis` (what the abstract says and what had been misread). A PMID listed under several topics has one line; its scores are the same in every topic. Some v1.1.0 lines confirm the v1.0.0 value (`old_n` = `new_n`) where the new extractor was wrong. |
| `changes_v1.1.0.csv` | Every row whose `n` changed between v1.0.1 and v1.1.0 (8,314 rows): `topic`, `pmid`, `first_author`, `year`, `old_n`, `new_n`, `old_score`, `new_score`, `old_reason`, `new_reason`, `source` (`trial_n_v4` or `n_corrections`). |
| `review/` | How the v1.1.0 `n` values were checked: `REVIEW.md` (procedure, error rates by round and type, decision) and the three review samples `round1_sample.csv` to `round3_sample.csv` (400 PMIDs each, with the v1.0.0 value, the extractor's value and the adjudicated value). |

The 36 topics cover supplements, nootropics, lifestyle protocols, sleep and circadian topics, prescription drugs and research peptides. Publication years run from 1970 to 2026.

Rows by study design:

| Design | Rows |
| --- | ---: |
| RCT | 15,889 |
| Meta-analysis | 5,646 |
| Systematic review | 2,227 |
| Cohort | 259 |
| Non-randomized trial | 24 |
| Uncontrolled human study | 3 |

Rows by score:

| Score | Rows |
| --- | ---: |
| 1 | 697 |
| 2 | 3,486 |
| 3 | 7,987 |
| 4 | 8,502 |
| 5 | 3,376 |

## Changelog

### 1.1.0 (2026-11-29)

What changed. The participant count `n` of every RCT row with an abstract was re-extracted from that abstract with a new extractor, `trial_n.py` v4, after a measured review. Hand-curated values in `n_corrections.csv` still override the extractor: the 203 PMIDs corrected in v1.0.1 plus 78 added in this release. 8,314 rows changed (8,035 PMIDs, 35 topics, all RCTs): 8,249 through the extractor and 65 through `n_corrections.csv`. `n` was filled on 3,004 rows that had none, blanked on 1,418 rows where the extractor found no single participant total, and changed to a different number on 3,892 rows. The score changed on 4,404 of these rows (3,491 up, 913 down), with `score_reason` changing with it. RCT rows with a blank `n` fell from 4,522 to 2,936. Every changed row, with old and new `n`, score and `score_reason`, is in `changes_v1.1.0.csv`.

Why. The v1.0.1 audit showed the v1.0.0 extractor often took a per-arm count, a dose, a duration or a source cohort as `n`, and missed spelled-out totals ("Forty-eight patients"). The review below estimates that about 59% of the RCT rows outside `n_corrections.csv` had a wrong `n` in v1.0.0 and v1.0.1.

How it was checked. Every RCT row where the new extractor and v1.0.0 disagree was sorted into 9 types. In each of three rounds, 340 disagreeing PMIDs (at least 25 per type where available) and 60 agreeing PMIDs were drawn at random. Their `n` was recorded blind from the title and abstract alone, and every case where that differed from the extractor or was uncertain was adjudicated by hand, plus a random 10% audit of the rest. Rounds 1 and 2 drove fixes to the extractor; round 3 used fresh PMIDs, measured the frozen v4 and was not used for tuning. Round 3 results:

- On the 8,321 disagreeing rows, v4 is wrong on 8.1% (95% CI 5.7-11.5%) and v1.0.0 on 97.6% (95.3-98.8%).
- On the 7,143 rows where both agree, both are wrong on 13.3% (6.9-24.2%). These rows kept their value unless the PMID was added to `n_corrections.csv`.
- Combining both, the estimated share of wrong `n` among non-curated RCT rows falls from 58.7% (v1.0.0 and v1.0.1) to 10.5% (v1.1.0).
- The pre-set target, an upper 95% bound of at most 5% on the disagreeing rows, was not met (11.5%). v4 was released anyway because its error is far below the old extractor's overall and it is right at least as often as v1.0.0 in every one of the 9 types.
- v4 is weakest where it reports a smaller number than v1.0.0 (48% wrong) or a larger one where v1.0.0 had not taken an "n =" value (31%), typically by taking a per-arm, subgroup, event or parent-trial count; and where it leaves `n` blank although the abstract gives an "n =" total (15%).

The 75 sampled PMIDs whose adjudicated value differed from v4, and 3 well-known trials where v4 was wrong and the v1.0.0 value was right, were added to `n_corrections.csv`. Procedure, per-type tables for all rounds and the three samples are in `review/`.

How the values are kept. The wiki build now stores the reviewed `n` of every PMID and reuses it, so a rebuild cannot silently shift a value; `trial_n.py` runs only for PMIDs not yet reviewed, and `n_corrections.csv` is applied last. `build_dataset.py` still fails if a row listed in `n_corrections.csv` disagrees.

What did not change. Rows (24,048), unique PMIDs (23,165), `design` and the design counts, `studies_pooled`, every non-RCT row, and every other column. The `Rows by score` and topic example tables above are recomputed from the v1.1.0 data.

### 1.0.1 (2026-11-29)

What was wrong. In v1.0.0 the extractor that reads `n` from trial abstracts sometimes took a dose label, a duration, an age, an event count, the size of a source cohort, a per-arm count or a planned sample size as the number of participants. For example, PMID 37543151 (Punukollu 2024) had `n` = 500, a dose label, instead of the 48 participants the abstract reports, so it was scored 5 (`RCT +blind +n200`) instead of 4 (`RCT +blind`).

How it was found. Auditor QA reported PMID 37543151. We then audited 431 RCT PMIDs whose `n` was a round number (a multiple of 50, 100 or more), or appeared in the abstract only next to a unit (mg, IU, g, weeks, years and similar), or did not appear in the abstract at all. Every one of those abstracts was re-read from a fresh PubMed download on 2026-11-29.

What changed. 203 PMIDs (211 rows, all RCTs) have a corrected `n`. The score changed on 143 of those rows (78 up, 65 down) and the `score_reason` code changed with it. On 80 PMIDs (82 rows) the abstract states no participant total, so `n` is now blank (scored `-n?`) rather than guessed. The `Rows by score` and topic example tables were recomputed from the corrected data at the time; they now show v1.1.0.

What did not change. `design`, `studies_pooled` and every other column, the number of rows (24,048) and unique PMIDs (23,165), and the design counts.

How the fix is kept. `trial_n.py` (v2 at the time, replaced by v4 in v1.1.0) was the corrected extractor, and `n_corrections.csv` lists every correction with the reason. `build_dataset.py` checks each listed RCT row against `n_corrections.csv` and fails if a rebuild disagrees, so the old errors cannot come back unnoticed. `n` outside these 203 PMIDs was not re-checked in v1.0.1; v1.1.0 re-extracted it and measured its accuracy.

Corrected PMIDs (a PMID listed under several topics has the same change in each):

| PMID | First author and year | Topic(s) | Old n | New n | Old score | New score |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 1413136 | Marckmann 1992 | omega-3-fatty-acids | 55 | 9 | 3 | 2 |
| 1936485 | Fontbonne 1991 | metformin | 95 | not reported | 4 | 3 |
| 3312133 | Katz 1987 | zinc | 15 | not reported | 3 | 3 |
| 7492867 | Riis 1995 | menopausal-hormone-therapy | 24 | not reported | 3 | 3 |
| 7675045 | Janatuinen 1995 | gluten-free-diet | 6 | not reported | 2 | 2 |
| 7712526 | Weber 1995 | creatine | 8 | 50 | 2 | 3 |
| 7772012 | Nand 1995 | menopausal-hormone-therapy | 6 | 32 | 1 | 2 |
| 8133793 | Adami 1993 | menopausal-hormone-therapy | 3 | 81 | 2 | 3 |
| 8538478 | Studd 1995 | menopausal-hormone-therapy | 12 | 214 | 2 | 4 |
| 8844631 | Hilditch 1996 | menopausal-hormone-therapy | 7 | 74 | 3 | 4 |
| 8933125 | Agren 1996 | omega-3-fatty-acids | 15 | 59 | 2 | 3 |
| 9166392 | Komulainen 1997 | menopausal-hormone-therapy, vitamin-d | 13100 | 464 | 5 | 5 |
| 9283055 | Kornhauser 1997 | menopausal-hormone-therapy | 90 | 55 | 4 | 4 |
| 9692075 | Tuppurainen 1998 | menopausal-hormone-therapy, vitamin-d | 13100 | 60 | 4 | 3 |
| 9932142 | Kruger 1998 | omega-3-fatty-acids | 18 | 65 | 2 | 3 |
| 10022414 | Komulainen 1999 | menopausal-hormone-therapy, vitamin-d | 13100 | 464 | 5 | 5 |
| 10091204 | Komulainen 1998 | menopausal-hormone-therapy | 13100 | 464 | 5 | 5 |
| 10213296 | Wauben 1999 | zinc | 35 | not reported | 3 | 2 |
| 10449693 | Cushman 1999 | menopausal-hormone-therapy | 36 | 365 | 4 | 5 |
| 10477361 | Leenders 1999 | creatine | 2 | not reported | 3 | 3 |
| 10655965 | Wensing 1999 | omega-3-fatty-acids | 3 | not reported | 2 | 2 |
| 10687880 | Heikkinen 2000 | menopausal-hormone-therapy | 13100 | 464 | 4 | 4 |
| 10882149 | Adami 2000 | menopausal-hormone-therapy | 3 | 107 | 3 | 4 |
| 10999778 | Peacock 2000 | vitamin-d | 4 | not reported | 3 | 3 |
| 11011847 | Willems 2000 | vitamin-b12 | 600 | not reported | 5 | 3 |
| 11153584 | Nagakura 2000 | omega-3-fatty-acids | 10 | 29 | 2 | 2 |
| 11282797 | Hartman 2001 | vitamin-b12 | 300 | not reported | 4 | 2 |
| 11297958 | Kalliomäki 2001 | probiotics | 6 | not reported | 3 | 3 |
| 11306204 | Nappi 2001 | menopausal-hormone-therapy | 7 | 50 | 2 | 3 |
| 11837985 | Marchioli 2001 | omega-3-fatty-acids | 1000 | not reported | 4 | 2 |
| 11924873 | Puri 2002 | omega-3-fatty-acids | 6 | 7 | 2 | 2 |
| 12150179 | Rosenfeldt 2002 | probiotics | 76 | not reported | 3 | 2 |
| 12185153 | Wade 2002 | vitamin-b12 | 24 | 138 | 3 | 4 |
| 12197367 | Huber 2002 | menopausal-hormone-therapy | 250 | 501 | 5 | 5 |
| 12424162 | Baqui 2002 | zinc | 14 | 8070 | 2 | 4 |
| 12521404 | Oncken 2002 | menopausal-hormone-therapy | 6 | 66 | 2 | 3 |
| 12570928 | Farag 2003 | menopausal-hormone-therapy | 3 | 39 | 3 | 4 |
| 12648884 | Haines 2003 | menopausal-hormone-therapy | 2 | 152 | 3 | 4 |
| 14506619 | Brilla 2003 | creatine | 2 | 35 | 3 | 4 |
| 14564313 | Yokoyama 2003 | omega-3-fatty-acids | 15000 | not reported | 4 | 2 |
| 14624050 | Grundt 2003 | omega-3-fatty-acids | 150 | 300 | 3 | 4 |
| 14725411 | Makonnen 2003 | zinc | 150 | 300 | 4 | 5 |
| 14725412 | Makonnen 2003 | zinc | 150 | 300 | 4 | 5 |
| 15302013 | Tavazzi 2004 | omega-3-fatty-acids | 7000 | 4624 | 5 | 5 |
| 15302228 | Mulchahey 2004 | melatonin | 100 | not reported | 4 | 3 |
| 15456517 | Besselink 2004 | probiotics | 200 | not reported | 4 | 2 |
| 15520759 | Rosenfeldt 2004 | probiotics | 6 | 41 | 3 | 4 |
| 15840110 | Ormerod 2005 | rapamycin | 6 | 24 | 2 | 2 |
| 16030435 | Mahabir 2005 | menopausal-hormone-therapy | 8 | not reported | 2 | 2 |
| 16354711 | Boran 2006 | zinc | 150 | not reported | 4 | 3 |
| 16472976 | Biolo 2006 | glutamine | 3 | not reported | 1 | 1 |
| 16670647 | Weiss 2006 | melatonin | 60 | 27 | 4 | 3 |
| 16741212 | Nemets 2006 | omega-3-fatty-acids | 16 | 28 | 2 | 2 |
| 16894336 | Nappi 2006 | menopausal-hormone-therapy | 7 | 40 | 2 | 3 |
| 16982486 | Kurugöl 2006 | zinc | 100 | 200 | 4 | 5 |
| 16996154 | Waligora-Dupriet 2007 | prebiotics | 19 | not reported | 3 | 3 |
| 17130579 | Ljungberg 2006 | probiotics | 200 | not reported | 3 | 1 |
| 17158003 | Eviö 2007 | menopausal-hormone-therapy | 4200 | 2181 | 4 | 4 |
| 17364275 | Carlsen 2007 | metformin, vitamin-b12 | 16 | not reported | 3 | 3 |
| 17615904 | Sazawal 2007 | zinc | 200 | not reported | 5 | 3 |
| 18460663 | Albert 2008 | vitamin-b12 | 150 | 5442 | 4 | 5 |
| 18477013 | Huurre 2008 | probiotics | 12 | 171 | 3 | 4 |
| 18544469 | Roser 2008 | cbd | 300 | 20 | 4 | 2 |
| 18557664 | Ford 2008 | vitamin-b12 | 150 | 299 | 4 | 5 |
| 19153374 | Viswanathan 2009 | vitamin-b12 | 150 | not reported | 4 | 3 |
| 19249410 | Macchia 2009 | omega-3-fatty-acids | 1400 | not reported | 5 | 3 |
| 19291931 | Campbell 2009 | menopausal-hormone-therapy | 750 | 50 | 4 | 3 |
| 19423946 | Matsuzaki 2009 | omega-3-fatty-acids | 1050 | not reported | 4 | 2 |
| 19664302 | Sjoberg 2010 | omega-3-fatty-acids | 12 | 67 | 2 | 3 |
| 19668346 | Miller 2009 | menopausal-hormone-therapy | 3 | not reported | 2 | 2 |
| 19873688 | Sullivan 2009 | liraglutide | 5000 | 746 | 4 | 4 |
| 20096138 | Ford 2010 | vitamin-b12 | 300 | not reported | 5 | 3 |
| 20230914 | Levis 2010 | menopausal-hormone-therapy | 5 | 283 | 3 | 5 |
| 20386343 | Nielsen 2010 | menopausal-hormone-therapy | 2 | not reported | 3 | 3 |
| 20443014 | Coksuer 2011 | menopausal-hormone-therapy | 6 | 32 | 2 | 3 |
| 20571774 | González-Bofill 2011 | menopausal-hormone-therapy | 10 | 1717 | 2 | 4 |
| 20578532 | Rampengan 2010 | probiotics | 12 | 43 | 2 | 3 |
| 20807460 | McAfee 2011 | red-meat | 4 | not reported | 3 | 3 |
| 20883985 | Ibáñez 2011 | metformin | 2 | 38 | 2 | 3 |
| 20964865 | Miller 2010 | omega-3-fatty-acids | 150 | not reported | 4 | 3 |
| 21147706 | Khadilkar 2010 | vitamin-d | 2 | 50 | 2 | 3 |
| 21504972 | Guillemard 2010 | probiotics | 500 | not reported | 5 | 3 |
| 21530211 | Maaløe 2011 | omega-3-fatty-acids | 8 | 56 | 2 | 3 |
| 21587143 | Cassani 2011 | probiotics | 5 | 40 | 1 | 2 |
| 21816056 | Garland 2011 | probiotics | 1100 | not reported | 5 | 3 |
| 22034645 | Papandreou 2012 | mediterranean-diet | 900 | 40 | 4 | 3 |
| 22267420 | Rechciński 2012 | melatonin | 30 | 60 | 4 | 4 |
| 22372405 | Jacobs 2012 | polyphenols | 24 | not reported | 3 | 3 |
| 22541738 | Díaz-López 2012 | mediterranean-diet | 80 | not reported | 3 | 2 |
| 22564993 | Bonanni 2012 | metformin | 100 | 200 | 4 | 5 |
| 22652586 | Kuitunen 2012 | probiotics | 3 | not reported | 2 | 2 |
| 22825497 | Hemsworth 2012 | probiotics | 64000 | 21 | 4 | 2 |
| 23490255 | Liu 2015 | vitamin-b12 | 8000 | not reported | 5 | 3 |
| 23636236 | Wadhwa 2013 | zinc | 370000 | 550 | 5 | 5 |
| 23680708 | Dajani 2013 | probiotics | 100 | not reported | 3 | 2 |
| 24229349 | Sánchez-Villegas 2013 | mediterranean-diet | 80 | not reported | 3 | 2 |
| 24297945 | Rini 2014 | rapamycin | 400 | not reported | 4 | 2 |
| 24299712 | Sanchez 2014 | probiotics | 3724 | not reported | 5 | 3 |
| 24488080 | Dawson-Hughes 2014 | vitamin-d | 2 | 279 | 3 | 5 |
| 24506910 | Maguire 2014 | vitamin-d | 750 | not reported | 4 | 2 |
| 24916558 | Kendall 2014 | creatine | 28 | not reported | 3 | 3 |
| 25005784 | Alves 2014 | magnesium | 2000 | not reported | 5 | 3 |
| 25069991 | Harman 2014 | menopausal-hormone-therapy | 36 | 727 | 4 | 5 |
| 25156453 | Ameye 2014 | menopausal-hormone-therapy | 100000 | not reported | 4 | 2 |
| 25245226 | Oncel 2015 | probiotics | 150 | 300 | 3 | 4 |
| 25306749 | Mkrtumian 2014 | metformin | 3 | not reported | 2 | 2 |
| 25365612 | Fallah 2014 | melatonin | 8 | 60 | 2 | 3 |
| 25369006 | Mostafavi 2014 | melatonin | 17 | 48 | 3 | 4 |
| 25414155 | Lovshin 2015 | liraglutide | 3 | not reported | 3 | 3 |
| 25706240 | Aroda 2015 | metformin | 10 | not reported | 3 | 3 |
| 25721698 | Clarke 2015 | vitamin-d | 100 | not reported | 4 | 3 |
| 25801871 | Pilz 2015 | vitamin-d | 100 | 200 | 4 | 5 |
| 26280945 | Alharbi 2016 | polyphenols | 6 | not reported | 2 | 2 |
| 26472263 | Çelik 2015 | cold-water-immersion | 72 | not reported | 2 | 1 |
| 26709241 | Forrester 2016 | glutamine | 8 | 39 | 3 | 4 |
| 26859091 | van den Berg 2016 | prebiotics | 24 | not reported | 3 | 3 |
| 27168455 | Prodeus 2016 | probiotics | 300 | not reported | 5 | 3 |
| 27217217 | Colgate 2016 | zinc | 3 | 700 | 2 | 4 |
| 27255079 | Barthow 2016 | probiotics | 1 | 400 | 3 | 5 |
| 27297848 | Delgado-Lista 2016 | mediterranean-diet | 7 | 1002 | 2 | 4 |
| 27393520 | Owen 2016 | menopausal-hormone-therapy | 36 | not reported | 4 | 3 |
| 27421538 | Henderson 2016 | menopausal-hormone-therapy | 6 | 567 | 3 | 5 |
| 27621158 | Smith 2016 | probiotics | 650 | 1302 | 4 | 4 |
| 27741153 | Del Piano 2016 | probiotics | 760000 | not reported | 4 | 2 |
| 27819485 | Fristad 2019 | omega-3-fatty-acids | 12 | 72 | 2 | 3 |
| 27825987 | Lefevre 2017 | probiotics | 40 | not reported | 4 | 3 |
| 27931142 | Closa-Monasterolo 2017 | prebiotics | 5 | 22 | 3 | 3 |
| 27935183 | Petrie 2017 | metformin | 500 | not reported | 5 | 3 |
| 28027911 | Grübler 2018 | vitamin-d | 100 | 200 | 4 | 5 |
| 28079729 | Grenov 2017 | probiotics | 200 | 400 | 4 | 4 |
| 28106245 | Pasanisi 2018 | mediterranean-diet, metformin | 2000 | not reported | 5 | 3 |
| 28193189 | Carlson 2017 | omega-3-fatty-acids | 900 | not reported | 5 | 3 |
| 28633001 | Schubert 2017 | high-intensity-interval-training | 4 | 30 | 2 | 3 |
| 28732480 | Crawley 2017 | metformin | 100 | not reported | 4 | 3 |
| 29049303 | Assaf-Balut 2017 | mediterranean-diet | 500 | not reported | 4 | 2 |
| 29316908 | Haroyan 2018 | curcumin | 12 | 201 | 3 | 5 |
| 29793665 | Rodríguez-Morán 2018 | magnesium | 100 | 198 | 4 | 4 |
| 30237505 | Bo 2018 | resveratrol | 500 | 192 | 5 | 4 |
| 30656549 | Basturk 2020 | probiotics | 12 | not reported | 3 | 3 |
| 30934881 | Lerchbaum 2019 | vitamin-d | 100 | 200 | 4 | 5 |
| 31012497 | Ballin 2019 | high-intensity-interval-training | 2 | 77 | 2 | 3 |
| 31525120 | Hassapidou 2020 | mediterranean-diet | 4500 | not reported | 4 | 2 |
| 31559434 | Jennings 2020 | mediterranean-diet | 1 | 1294 | 2 | 4 |
| 31608447 | Liu 2020 | curcumin | 24 | 16 | 2 | 2 |
| 31637467 | Bremmell 2020 | omega-3-fatty-acids | 24 | not reported | 2 | 2 |
| 31793486 | Ogbutor 2019 | grip-strength-training | 200 | 400 | 3 | 3 |
| 31963708 | Hachem 2020 | omega-3-fatty-acids | 24 | not reported | 1 | 1 |
| 32383748 | Freiberg 2020 | zinc | 15 | 254 | 3 | 5 |
| 32439860 | Freedman 2020 | probiotics | 500000 | 816 | 4 | 4 |
| 32441473 | Kushner 2020 | semaglutide | 5000 | not reported | 5 | 3 |
| 32600858 | Turco 2021 | probiotics | 4 | 241 | 3 | 5 |
| 32662862 | Marc 2020 | omega-3-fatty-acids | 800 | 461 | 5 | 5 |
| 32756643 | Romão da Silva 2020 | probiotics | 2 | 40 | 3 | 4 |
| 32880220 | Miller 2021 | menopausal-hormone-therapy | 3 | not reported | 3 | 3 |
| 33232912 | van der Wurff 2020 | omega-3-fatty-acids | 12 | not reported | 3 | 3 |
| 33507839 | Bartley 2021 | cold-water-immersion | 100 | 29 | 3 | 2 |
| 33773565 | Ravi 2021 | metformin | 6 | 51 | 2 | 3 |
| 33916192 | Cukrowska 2021 | probiotics | 918 | 151 | 5 | 4 |
| 34004226 | Li 2021 | probiotics | 4 | not reported | 3 | 3 |
| 34067524 | Murphy 2021 | magnesium | 300 | 19 | 3 | 1 |
| 34427052 | Carreras-Badosa 2022 | metformin | 24 | 18 | 3 | 3 |
| 34607196 | Pantzaris 2021 | omega-3-fatty-acids | 30 | 40 | 4 | 4 |
| 34999679 | Zarin 2022 | probiotics | 250 | 500 | 5 | 5 |
| 35065636 | Arabnezhad 2022 | curcumin | 3 | 76 | 3 | 4 |
| 35285173 | Seino 2022 | liraglutide | 9 | 466 | 2 | 4 |
| 35344191 | Stafford 2022 | semaglutide | 300 | not reported | 4 | 2 |
| 35361440 | Djoussé 2022 | omega-3-fatty-acids | 69 | not reported | 4 | 3 |
| 35871917 | Shafie 2022 | probiotics | 12 | 66 | 3 | 4 |
| 36215226 | Jolliffe 2022 | vitamin-d | 1550 | 6200 | 3 | 3 |
| 36725893 | Nuzhat 2023 | prebiotics, probiotics | 6 | 67 | 3 | 4 |
| 36803360 | Umpreecha 2023 | cbd | 100 | not reported | 4 | 3 |
| 36875472 | Yan 2023 | probiotics | 6 | 77 | 3 | 4 |
| 36904299 | Peris-Martínez 2023 | omega-3-fatty-acids | 3 | 34 | 1 | 2 |
| 37137616 | Kambale 2023 | probiotics | 200 | 400 | 4 | 4 |
| 37355004 | Amminger 2024 | omega-3-fatty-acids | 25 | 233 | 3 | 5 |
| 37543151 | Punukollu 2024 | ashwagandha | 500 | 48 | 5 | 4 |
| 38384124 | Gao 2024 | glutamine | 100 | 300 | 4 | 5 |
| 38431857 | Milgrom 2024 | mediterranean-diet, time-restricted-eating | 16 | 40 | 2 | 3 |
| 38437855 | Kawahara 2024 | vitamin-d | 28 | 1094 | 3 | 5 |
| 38589346 | Asghari 2024 | curcumin, omega-3-fatty-acids | 12 | 100 | 3 | 4 |
| 38869264 | Elbakry 2024 | melatonin | 31 | 100 | 4 | 4 |
| 38914124 | Mann 2024 | semaglutide | 550 | not reported | 5 | 3 |
| 38931184 | Satyanarayana 2024 | vitamin-d | 3 | not reported | 2 | 2 |
| 39151115 | Grimison 2024 | cbd | 250 | 147 | 5 | 4 |
| 39189761 | Wyatt 2024 | vitamin-d | 12 | not reported | 3 | 3 |
| 39286985 | Yang 2024 | prebiotics | 300 | 200 | 5 | 5 |
| 39546036 | Sedighi 2024 | curcumin | 60 | 70 | 4 | 4 |
| 39570992 | Gleason 2024 | menopausal-hormone-therapy | 48 | 275 | 4 | 5 |
| 39922497 | Gold 2025 | vitamin-d | 50 | 25871 | 3 | 4 |
| 40005000 | Anania 2025 | probiotics | 12 | not reported | 3 | 3 |
| 40072608 | Rais 2025 | omega-3-fatty-acids | 800 | not reported | 5 | 3 |
| 40412397 | Klingenberg 2025 | probiotics | 1000 | 2000 | 5 | 5 |
| 40711960 | Eigl 2025 | metformin | 300 | 166 | 5 | 4 |
| 40846590 | Rasmussen 2026 | cbd | 100 | 200 | 4 | 5 |
| 40873122 | Lara 2025 | rhodiola-rosea | 5 | 18 | 3 | 3 |
| 40966617 | Li 2025 | polyphenols | 65 | 598 | 4 | 5 |
| 41296071 | Andrade-Platas 2025 | probiotics | 300 | 75 | 5 | 4 |
| 41399984 | Wu 2026 | probiotics | 100 | not reported | 4 | 3 |
| 42123439 | Yaikwawong 2026 | curcumin | 12 | 114 | 3 | 4 |
| 42124006 | Goh 2026 | probiotics | 14 | 152 | 3 | 4 |
| 42233552 | Tuttle 2026 | semaglutide | 2000 | not reported | 5 | 3 |
| 42251202 | Parr 2026 | time-restricted-eating | 4 | not reported | 2 | 2 |
| 42895923 | Paquin 2026 | mediterranean-diet | 80 | 200 | 3 | 4 |

### 1.0.0 (2026-11-28)

Initial release.

## Quick start

With pandas:

```python
import pandas as pd

df = pd.read_csv("studies.csv", dtype={"pmid": str})

# Count rows by design
print(df["design"].value_counts())

# RCTs scored 4 or 5 for one topic
strong = df[(df["topic"] == "vitamin-d") & (df["design"] == "RCT") & (df["score"] >= 4)]
print(len(strong))
print(strong[["pmid", "first_author", "year", "n", "score_reason", "pubmed_url"]].head())
```

With the standard library only:

```python
import csv
from collections import Counter

with open("studies.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

# Count rows by design
print(Counter(r["design"] for r in rows))

# RCTs scored 4 or 5 for one topic
strong = [
    r for r in rows
    if r["topic"] == "vitamin-d" and r["design"] == "RCT" and int(r["score"]) >= 4
]
print(len(strong))
for r in strong[:5]:
    print(r["pmid"], r["first_author"], r["year"], r["score_reason"])
```

A PMID listed under two topics appears as two rows. To count papers instead of listings, deduplicate on `pmid` first.

## Columns

`studies.csv` and `studies.json`:

| Column | Description |
| --- | --- |
| `topic` | Topic slug. Matches a wiki page; see `topics.csv` for the URL. |
| `pmid` | PubMed identifier. |
| `title` | Article title as indexed in PubMed. |
| `first_author` | Surname of the first author. |
| `year` | Publication year. |
| `journal` | Journal, as the PubMed abbreviation. |
| `design` | One of `RCT`, `Meta-analysis`, `Systematic review`, `Cohort`, `Non-randomized trial`, `Uncontrolled human study`. |
| `n` | Number of participants stated in the abstract. For trials: the total randomized or enrolled in this trial or report if stated, otherwise the stated overall participant count (completers or analysed included). Blank when the abstract gives only per-arm or subgroup counts, only a planned size, several separate trials without a combined total, or no count. Never computed by summing arms. RCT values come from `trial_n.py` unless the PMID is in `n_corrections.csv`. For reviews it is the total pooled participants when stated. |
| `studies_pooled` | Number of studies pooled, parsed from the abstract. Mostly filled for meta-analyses. Blank when not stated or implausible. |
| `score` | Study-design score, 1 to 5. |
| `score_reason` | Code string showing how the score was reached, for example `RCT +blind +n200`. |
| `pubmed_url` | Link to the PubMed record. |
| `biohackerwiki_studies_page` | The wiki page that lists this study for the topic. |

`topics.csv`:

| Column | Description |
| --- | --- |
| `topic` | Topic slug, as used in `studies.csv`. |
| `category` | Wiki section the topic belongs to. |
| `biohackerwiki_page` | The wiki article for the topic. |
| `biohackerwiki_studies_page` | The wiki page listing the topic's studies. |
| `pubmed_records_found` | Records the PubMed search returned for the topic. |
| `records_listed` | Records kept in the listing, which is the number of rows for the topic in `studies.csv`. |

## How scores work

The score describes how much weight the study's design can carry. It says nothing about whether the result was positive. The rule is published on the wiki's [study scores page](https://biohackerwiki.com/about/study-scores) and is summarized here.

Starting points:

| Design | Code in `score_reason` | Starting score |
| --- | --- | ---: |
| Meta-analysis | `MA` | 4 |
| Systematic review without pooled analysis | `SR` | 3 |
| RCT | `RCT` | 3 |
| Prospective cohort | `COH` | 2 |

`NRT` (non-randomized trial) and `UNC` (uncontrolled human study) are the design codes for the remaining 27 rows.

Adjustments:

| Code | Applies to | Change | Condition |
| --- | --- | ---: | --- |
| `+large` | Reviews | +1 | 15 or more studies pooled, or 5,000 or more participants |
| `-few` | Reviews | -1 | Fewer than 5 studies |
| `-nonRCT` | Reviews | -1 | Abstract describes observational or animal data and no randomized trials |
| `+blind` | Trials | +1 | Double-blind, placebo or sham controlled |
| `open` | Trials | 0 | No blinding or placebo described |
| `+n200` | Trials | +1 | 200 or more participants |
| `-n<30` | Trials | -1 | Fewer than 30 participants |
| `-n?` | Trials | -1 | Sample size not stated in the abstract |
| `-pilot` | Trials | -1 | Pilot, feasibility or preliminary study |
| `-acute` | Trials | -1 | Single dose or session with no follow-up in weeks or months |
| `+n10k` | Cohorts | +1 | 10,000 or more participants |
| `-small` | Cohorts | -1 | Under 100 participants, or size not stated |
| `-industry` | Any | -1 | Abstract states company funding |
| `NOABS` | Any | score 1 | No abstract in PubMed, so the study can't be assessed |

Final scores are capped to the range 1 to 5.

Scores are applied by a fixed script to the PubMed record (publication type, abstract, funding statement). Nobody adjusts them by hand. They can be wrong when an abstract is vague.

## Scope and search method

The search definition, as stated on the site:

> Human RCTs, systematic reviews and meta-analyses indexed in PubMed (plus prospective cohorts for sauna, cold exposure and red meat, non-randomized trials for fasting and autophagy and whole-body cryotherapy, and uncontrolled human reports for BPC-157). Searched October 15, 2026 for the first 16 topics and November 3, 2026 for the rest.

Records were found with MeSH and title searches plus publication-type filters. Study protocols, retracted papers, comments and letters are left out.

Where a search returns more than about 300 records, the list keeps every review but only the trials that measured an effect the wiki article covers. For many topics `records_listed` in `topics.csv` is therefore smaller than `pubmed_records_found`. This is a curated listing, not an exhaustive census of PubMed.

### Example: share of listed rows scored 4 or 5, by topic

Among topics with at least 100 rows, the five highest and five lowest shares are:

| Topic | Rows | % scored 4-5 | Mean score |
| --- | ---: | ---: | ---: |
| semaglutide | 366 | 69.7 | 4.00 |
| vitamin-d | 1,777 | 67.1 | 3.85 |
| curcumin | 653 | 62.3 | 3.60 |
| zinc | 720 | 61.8 | 3.72 |
| probiotics | 3,524 | 61.7 | 3.67 |
| ... | | | |
| high-intensity-interval-training | 1,112 | 23.3 | 2.80 |
| heart-rate-variability-biofeedback | 142 | 19.7 | 2.69 |
| red-meat | 509 | 18.5 | 2.71 |
| grip-strength-training | 122 | 14.8 | 2.68 |
| cold-water-immersion | 187 | 11.8 | 2.26 |

This table measures how strong the study designs are among what the wiki lists for each topic. It does not measure how well a supplement, drug or practice works. A topic can rank low here and still have consistent findings, or rank high and have mostly null results. Listing filters also differ by topic, so compare with care.

## Limitations

- `n` for RCTs is read from abstracts by pattern matching, and its accuracy is now measured (see `review/`). Among the rows re-extracted in v1.1.0, about 8% of values are estimated to be wrong; among the RCT rows whose value did not change, about 13%. Errors concentrate where the extractor took a per-arm, subgroup, event or parent-trial count, or left `n` blank although the abstract states an "n =" total. The 281 PMIDs in `n_corrections.csv` were checked by hand and are reliable. Treat other values as approximate and follow `pubmed_url` for the abstract.
- `studies_pooled` is also parsed from abstract text by pattern matching and can be wrong.
- 733 implausible `studies_pooled` values were blanked before release. One known error was corrected: PMID 40056718 (Bulman 2025) now shows 18 studies pooled.
- The same PMID appears once per topic it is listed under, so there are 24,048 rows but 23,165 unique PMIDs.
- Replication is not scored per study.
- A high score means a strong design, not a correct or applicable result.
- Scores come from the abstract and PubMed metadata only, so a vague abstract can produce a wrong score.
- Summaries on the wiki carry the authors' framing.
- This is not a systematic review of any topic, and it is not medical advice.

## What is not included

Abstracts and the wiki's one-line summaries of findings are deliberately left out, because abstract text can be publisher-copyrighted. Follow `pubmed_url` for the abstract, or `biohackerwiki_studies_page` to see the study in context on the [wiki's topic pages](https://biohackerwiki.com).

## License and citation

The data files (`studies.csv`, `studies.json`, `topics.csv`) are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode). `build_dataset.py` and `trial_n.py` are MIT-licensed. See `LICENSE`.

Suggested citation:

> Biohacker Wiki (2026). Biohacker Wiki Evidence Dataset (v1.1.0) [Data set]. https://biohackerwiki.com

Machine-readable citation metadata is in `CITATION.cff`.

Versions are tagged; the next refresh is planned after the wiki adds more topics.

Related repositories:

- This dataset: https://github.com/shep-analytics/biohackerwiki-evidence-dataset
- Wiki source: https://github.com/shep-analytics/biohackerwiki

## Corrections

If a row is wrong (a misparsed sample size, a wrong design label, a score that does not match the abstract), report it through the [Biohacker Wiki corrections page](https://biohackerwiki.com/about/corrections) or open a GitHub issue on this repository. Please include the PMID and the topic.

---

AI-assisted summary. Not medical advice.
