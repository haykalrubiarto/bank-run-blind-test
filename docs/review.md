# Review against the plan

The finished work, compared line by line with [analysis_plan.md](analysis_plan.md) as frozen at `score-frozen`. The key results were also recalculated from the raw files with separate code: the 903 scored banks, the 867 in the main result, and all three main-test shares matched exactly. The bootstrap intervals matched closely, using a different random seed.

## Did the work follow the plan?

| Plan item | Followed? | Evidence |
|---|---|---|
| Score formula, average ranks for ties, ranked once on 903 banks | Yes | `src/score.py` and the scores are unchanged since the tag |
| Missing values and zero or negative equity left out and named | Yes | `outputs/excluded_banks.csv` |
| Failed banks counted as worst, with no invented percentage | Yes | `tests/test_outcomes.py`, `tests/test_evaluate.py` |
| Failure takes priority over the merger rule | Yes | Silicon Valley Bank and Signature are both kept |
| Merger and branch-sale banks left out of the main result | Yes | 36 banks in `outputs/left_out_of_main.csv` |
| Other banks with no March report listed | None found | Every gap is a failure or a deal |
| Main test, backup test, bootstrap settings | Yes | `src/evaluate.py` |
| Three rivals, with uncertainty in the difference | Yes | `outputs/differences.csv`; random guessing is shown as a range |
| Three extra checks | Yes | `outputs/results.csv` |
| Two machine learning models, no tuning, unseen banks | Yes | `src/benchmark.py` |
| Stress test | Yes | `src/stress_test.py` |
| Wording rules for "beats" | Yes, after a correction | README and [results.md](results.md); see corrections below |

## Deviations and additions

1. **Exploratory analysis was added** after the results were seen: the reasons for misses, L on its own, falls of 10% or more, and where the score placed the six banks named by Kelly and Rose. It is labelled exploratory and does not change any planned test.
2. **One helper changed after the freeze.** `load_ffiec` in `src/data_check.py` can now also read available-for-sale bond values, for the exploratory section. It also now turns any non-numeric value into a blank instead of stopping with an error. The frozen 2022 data and scores rebuild identically.
3. **The design flaw was not fixed.** Banks with no hidden losses cannot be flagged: 416 of the 867, including the 358 with no held-to-maturity bonds. Fixing this after seeing the outcome would have broken the freeze.

4. **A Tableau dashboard was added.** It was not in the plan and shows the same results.

No planned test was changed or dropped.

## Corrections made after publishing

A second review on 30 December 2026 found no wrong test results, but these write-ups needed correcting:

1. **The frozen plan has a wrong count.** It says 368 banks have L of exactly zero. The right number is 414. 368 is the number with no held-to-maturity bonds. The plan is left as frozen, and no score is affected.
2. **The design flaw was understated.** The README and results counted only the 358 banks with no held-to-maturity bonds. Another 58 held such bonds but had no hidden losses, and could not be flagged either.
3. **The README did not mention size alone.** The plan requires it to say when we cannot tell the score apart from a rival.
4. **The extra checks were only partly written up.** The backup-test results were in `outputs/results.csv` but not in results.md.
5. **The Tableau dashboard left out two caveats.** It did not mention the design flaw or the tie with size alone. Both were added to the workbook.

Two more were corrected on 31 December 2026:

6. **The README left out a result.** On the 501 banks whose reports were not updated later, size alone found 33.3% and the score 19.6%. Only results.md said so.
7. **One interval was rounded wrongly.** results.md gave the score's Spearman interval as 0.08 to 0.22 in one table. The upper end is 0.2147, so it is 0.21.

## Worth knowing

- **Seen before the freeze:** the names and dates of failed banks, and the list of merger events for the quarter. Both were needed to write the rules. Neither download included deposit figures.
- **First 2023 deposit download:** after the `score-frozen` tag was created and pushed. `src/fetch_2023.py` refuses to run if the tag is missing or the frozen files have changed.
- **What the freeze cannot prove:** the 2023 bank failures were public knowledge when the score was designed.
- **Tableau:** the workbook was opened and checked in Tableau 2026.3.3, and its data matches the CSV files.
