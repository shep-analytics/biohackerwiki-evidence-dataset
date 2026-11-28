# Biohacker Wiki Evidence Dataset

A table of 24,048 published human studies across 36 health topics, each with a 1-5 study-design score, exported from the study lists on [Biohacker Wiki](https://biohackerwiki.com).

- Version: 1.0.0
- Data as of: 2026-11-03
- Released: 2026-11-28
- DOI: assigned on Zenodo release. The DOI badge will be added here once it is minted.

## Contents

| File | What it holds |
| --- | --- |
| `studies.csv` | One row per topic x PubMed record: 24,048 rows, 23,165 unique PMIDs. |
| `studies.json` | The same rows as `studies.csv`. `year`, `score`, `n` and `studies_pooled` are numbers, and missing values are `null`. The rows sit under the `rows` key, next to `dataset`, `version` and `data_as_of`. |
| `topics.csv` | One row per topic (36 rows): `topic`, `category`, `biohackerwiki_page`, `biohackerwiki_studies_page`, `pubmed_records_found`, `records_listed`. |
| `build_dataset.py` | The script that produced these files from the wiki's internal table. It is included to show exactly what was done; it reads the internal table, which is not in this repository, so it does not run from a fresh clone. |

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
| 1 | 825 |
| 2 | 4,428 |
| 3 | 8,171 |
| 4 | 7,422 |
| 5 | 3,202 |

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
| `n` | Number of participants, parsed from the abstract text. Blank when not stated. For reviews it is the total pooled participants when stated. |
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
| semaglutide | 366 | 67.5 | 3.96 |
| vitamin-d | 1,777 | 64.2 | 3.78 |
| liraglutide | 727 | 54.9 | 3.59 |
| zinc | 720 | 54.7 | 3.61 |
| probiotics | 3,524 | 54.5 | 3.56 |
| ... | | | |
| red-meat | 509 | 18.7 | 2.68 |
| creatine | 479 | 17.5 | 3.03 |
| heart-rate-variability-biofeedback | 142 | 16.9 | 2.56 |
| grip-strength-training | 122 | 12.3 | 2.43 |
| cold-water-immersion | 187 | 10.7 | 2.16 |

This table measures how strong the study designs are among what the wiki lists for each topic. It does not measure how well a supplement, drug or practice works. A topic can rank low here and still have consistent findings, or rank high and have mostly null results. Listing filters also differ by topic, so compare with care.

## Limitations

- `n` and `studies_pooled` are parsed from abstract text by pattern matching and can be wrong. For example, a year or an age can be misread as a count.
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

The data files (`studies.csv`, `studies.json`, `topics.csv`) are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode). `build_dataset.py` is MIT-licensed. See `LICENSE`.

Suggested citation:

> Biohacker Wiki (2026). Biohacker Wiki Evidence Dataset (v1.0.0) [Data set]. https://biohackerwiki.com

Machine-readable citation metadata is in `CITATION.cff`.

Versions are tagged; the next refresh is planned after the wiki adds more topics.

Related repositories:

- This dataset: https://github.com/shep-analytics/biohackerwiki-evidence-dataset
- Wiki source: https://github.com/shep-analytics/biohackerwiki

## Corrections

If a row is wrong (a misparsed sample size, a wrong design label, a score that does not match the abstract), report it through the [Biohacker Wiki corrections page](https://biohackerwiki.com/about/corrections) or open a GitHub issue on this repository. Please include the PMID and the topic.

---

AI-assisted summary. Not medical advice.
