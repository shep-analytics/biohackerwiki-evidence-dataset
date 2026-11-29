# v1.1.0 review: accuracy of the trial participant count (`n`)

This folder documents how the `n` of every RCT row was re-extracted for v1.1.0 and how accurate the
result was measured to be. The row-level changes are in `../changes_v1.1.0.csv`; the curated values
that override the extractor are in `../n_corrections.csv`.

## Truth rule

`n` is the total randomized or enrolled in this trial or report, if the abstract states it. Otherwise
it is the stated overall participant count of this trial or report, including a completer or analysed
total (as for PMID 8844631 in v1.0.1). It is blank when the abstract gives only per-arm or subgroup
counts, only a planned or target size, several separate trials without a combined total, or no count.
Counts are never summed. This is the dataset's existing convention; it did not change in v1.1.0.

## Procedure

1. **Disagreement set.** Every RCT row where the candidate extractor and v1.0.0 give a different `n`,
   excluding PMIDs already in `n_corrections.csv`. Each row gets one of 9 types (first match wins):

   | Type | Meaning |
   | --- | --- |
   | `NEW_BLANK_OLD_UNIT` | Extractor blank; the v1.0.0 number sits next to a unit, dose, age or duration, inside another token, or is absent from the abstract. |
   | `NEW_BLANK_OLD_NEQ` | Extractor blank; v1.0.0 took an "n =" value. |
   | `NEW_BLANK_OTHER` | Extractor blank; v1.0.0 took a count before a participant noun. |
   | `OLD_BLANK_GAIN` | v1.0.0 blank; extractor gives a number. |
   | `SPELLED` | Both numbers; the extractor's value is a spelled number or a joined thousands group ("Forty-eight", "1,002"). |
   | `OLD_UNIT` | Both numbers; the v1.0.0 value is unit, dose or age adjacent, a fragment, or absent. |
   | `OLD_NEQ_ARM` | Both numbers; v1.0.0 took an "n =" value and the extractor's value is larger (typically v1.0.0 took one arm). |
   | `NEW_LARGER_OTHER` | Both numbers; the extractor's value is larger, other cases. |
   | `NEW_SMALLER` | Both numbers; the extractor's value is smaller. |

2. **Sample.** A stratified random sample of 340 disagreement PMIDs (at least 25 per type where that
   many were available, the rest proportional to type size), plus 60 control PMIDs where v1.0.0 and the
   extractor agree. 400 PMIDs per round.
3. **Blind annotation.** The annotator saw only the title and abstract, never v1.0.0, the extractor's
   value or the type, and recorded `n` under the truth rule with a supporting quote and a confidence.
4. **Adjudication.** A human adjudicated every case where the annotation differed from the extractor
   or was low-confidence, plus a random 10% audit of the agreeing cases (53, 56 and 61 audited items
   in rounds 1 to 3; no annotation errors found). The adjudicated value is the truth.
5. **Estimation.** Correct means exact equality with the truth (blank equals blank). Per type: error
   rates of v1.0.0 and the extractor with Wilson 95% intervals. Over the disagreement set: a weighted
   rate (each type weighted by its row count) with a stratified, finite-population-corrected interval.
6. **Pre-set criteria.** (a) the extractor's upper 95% bound is below v1.0.0's lower bound; (b) the
   extractor's upper 95% bound is at most 5%; (c) in no type is the extractor right less often than
   v1.0.0.

## Three rounds

| Round | Extractor measured | Seed | Sample | Disagreement rows | v1.0.0 error | Extractor error | Control error (both) |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| 1 | trial_n v2 | 20261129 | fresh | 7,846 | 96.9% (94.5-98.3) | 14.6% (11.2-18.7) | 13.3% (6.9-24.2) |
| 2 | trial_n v3 | 20261130 | holdout: round-1 PMIDs excluded | 8,215 | 96.6% (94.0-98.0) | 10.6% (7.8-14.3) | 15.0% (8.1-26.1) |
| 3 | trial_n v4 | 20261131 | holdout: rounds 1-2 excluded | 8,321 | 97.6% (95.3-98.8) | 8.1% (5.7-11.5) | 13.3% (6.9-24.2) |

Rounds 1 and 2 were used to find failure patterns and fix them as general rules in the next version
(v3, then v4; see the docstring of `../trial_n.py`). Round 3 was not used for tuning: v4 was frozen
before it was measured, and only the adjudicated truths of round 3 were added to `n_corrections.csv`
afterwards. Round 3 is therefore the release measurement. The v1.0.0 error is near 100% by
construction: on rows where two extractors disagree, at most one of them can be right.

## Round 3 (v4) by type

| Type | Disagreement rows | Sampled | v1.0.0 right | v4 right | v1.0.0 error (95% CI) | v4 error (95% CI) |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| NEW_BLANK_OLD_UNIT | 61 | 11 | 0 | 10 | 100.0% (74.1-100.0) | 9.1% (1.6-37.7) |
| NEW_BLANK_OLD_NEQ | 904 | 39 | 3 | 33 | 92.3% (79.7-97.3) | 15.4% (7.2-29.7) |
| NEW_BLANK_OTHER | 436 | 32 | 3 | 28 | 90.6% (75.8-96.8) | 12.5% (5.0-28.1) |
| OLD_BLANK_GAIN | 3,003 | 72 | 0 | 72 | 100.0% (94.9-100.0) | 0.0% (0.0-5.1) |
| SPELLED | 1,579 | 50 | 1 | 46 | 98.0% (89.5-99.6) | 8.0% (3.2-18.8) |
| OLD_UNIT | 93 | 26 | 0 | 23 | 100.0% (87.1-100.0) | 11.5% (4.0-29.0) |
| OLD_NEQ_ARM | 1,734 | 52 | 1 | 48 | 98.1% (89.9-99.7) | 7.7% (3.0-18.2) |
| NEW_LARGER_OTHER | 235 | 29 | 2 | 20 | 93.1% (78.0-98.1) | 31.0% (17.3-49.2) |
| NEW_SMALLER | 276 | 29 | 1 | 15 | 96.6% (82.8-99.4) | 48.3% (31.4-65.6) |
| **Weighted, disagreement set** | **8,321** | **340** | | | **97.6% (95.3-98.8)** | **8.1% (5.7-11.5)** |
| Control (v1.0.0 = v4) | 7,143 | 60 | 52 | 52 | 13.3% (6.9-24.2) | 13.3% (6.9-24.2) |

`NEW_BLANK_OLD_UNIT` had only 11 PMIDs left after the round 1 and 2 PMIDs were excluded, so all 11
were sampled.

Estimated share of wrong `n` over the 15,464 non-curated RCT rows with an abstract (disagreement plus
control rows, weighted by row count): **v1.0.0/v1.0.1 58.7%, v4 10.5%**. This is an estimate from the
two strata above, not a census.

Where v4 is still weakest: `NEW_SMALLER` (48% wrong) and `NEW_LARGER_OTHER` (31%), mostly where it took
one arm, a subgroup, an event count or the parent trial's size; and `NEW_BLANK_OLD_NEQ` (15%), where it
left `n` blank although the abstract states a total in "n =" form.

## Decision

| Criterion | Result |
| --- | --- |
| (a) v4 clearly better than v1.0.0 (11.5% < 95.3%) | met |
| (b) v4 upper 95% bound at most 5% | **not met** (11.5%) |
| (c) v4 no worse than v1.0.0 in any type | met (v4 right at least as often in all 9 types) |

v4 was released although criterion (b) was not met. On the rows it changes, it is wrong about 8% of
the time where v1.0.0 was wrong about 98% of the time; over all non-curated RCT rows the estimated
share of wrong `n` falls from about 59% to about 11%; and it is no worse than v1.0.0 in any of the 9
types. Keeping v1.0.0 would have kept far more wrong values than switching.

78 PMIDs were then added to `n_corrections.csv`, which overrides the extractor in every build: the 75
sampled PMIDs (13, 9 and 53 in rounds 1 to 3) whose adjudicated truth differed from v4, and 3 well-known
trials where v4 was wrong and the v1.0.0 `n` was right, found when the wiki's articles were checked
(PMIDs 30415629, 27506222, 24573661; the same check also flagged 33951361, which was already in the
round 3 sample).

## Files

| File | What it holds |
| --- | --- |
| `round1_sample.csv`, `round2_sample.csv`, `round3_sample.csv` | The 400 sampled PMIDs of each round: `pmid`, `stratum` (one of the 9 types or `CONTROL`), `v1_0_0_n`, `extractor_n` (v2, v3 and v4 in rounds 1, 2 and 3), `adjudicated_n` (the truth: the adjudicated value where the case was adjudicated, else the blind annotation). Blank means no participant total. |

Abstracts are not included; follow `https://pubmed.ncbi.nlm.nih.gov/<pmid>/`.
