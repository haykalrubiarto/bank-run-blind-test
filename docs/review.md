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
| Wording rules for "beats" | Yes | README and [results.md](results.md) |

## Deviations and additions

1. **Exploratory analysis was added** after the results were seen: the reasons for misses, L on its own, and falls of 10% or more. It is labelled exploratory and does not change any planned test.
2. **One helper changed after the freeze.** `load_ffiec` in `src/data_check.py` can now also read available-for-sale bond values, for the exploratory section. The frozen 2022 data and scores rebuild identically.
3. **The design flaw was not fixed.** Banks with no held-to-maturity bonds cannot be flagged. Fixing this after seeing the outcome would have broken the freeze.

No planned test was changed, dropped or left unreported.

## Worth knowing

- **Seen before the freeze:** the names and dates of failed banks, and the list of merger events for the quarter. Both were needed to write the rules. Neither download included deposit figures.
- **First 2023 deposit download:** after the `score-frozen` tag was created and pushed. `src/fetch_2023.py` refuses to run if the tag is missing or the frozen files have changed.
- **What the freeze cannot prove:** the 2023 bank failures were public knowledge when the score was designed.
- **Tableau:** the workbook was opened and checked in Tableau 2026.3.3, and its data matches the CSV files. The steps for building it by hand have not been followed click by click.
