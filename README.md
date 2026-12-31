# Bank Run Blind Test

[![Tests](https://github.com/haykalrubiarto/bank-run-blind-test/actions/workflows/tests.yml/badge.svg)](https://github.com/haykalrubiarto/bank-run-blind-test/actions/workflows/tests.yml)

**Could end-2022 bank reports have shown which US banks would lose the most deposits in early 2023?** A bank supervisor or credit analyst could use such a signal to decide which banks to read about first.

## Result

**Partly.** A simple score, fixed before any 2023 deposit data was opened, caught 19 of the 87 worst outflows. Guessing would catch about 9. The share of uninsured deposits did at least as well on its own, so adding bond losses did not help.

![Fragility score against deposit change for 867 US banks](outputs/signature_chart.png)

| Ranking of 867 banks | Worst 10% found | 95% interval |
|---|---|---|
| **Score** | 21.8% | 13.8% to 28.7% |
| Uninsured deposits alone | 27.6% | 19.5% to 36.8% |
| Bank size alone | 21.8% | 13.8% to 31.0% |
| Random order | 10.0% | 4.6% to 16.1% |
| Logistic regression, trained on 2023 outcomes | 24.4% | |
| Random forest, trained on 2023 outcomes | 25.2% | |

- The score beats guessing, but it cannot be told apart from uninsured deposits alone: the difference runs from -16.1 to +2.3 points. The same is true for size alone.
- The two trained models were tested on banks they had not seen, and still did no better than uninsured deposits. These balance-sheet measures seem to hold limited information about who lost deposits.

Look up any of the 903 scored banks in the **[interactive dashboard](https://public.tableau.com/app/profile/haykal.rubiarto/viz/bank_run_blind_test/Blindtest)**.

## How it works

The data is the 31 December 2022 report of every FDIC-insured bank with $1 billion or more in assets. Of 989 banks, 903 have the data needed.

Each bank gets two ranks, and the score is their average:

- **U**, uninsured deposits / domestic deposits. These depositors have a reason to run.
- **L**, unrealised losses on held-to-maturity bonds / equity. Banks do not deduct these losses from equity, so they are easy to miss.

The score and [the test rules](docs/analysis_plan.md) were frozen at the git tag `score-frozen`. Only then were the 31 March 2023 reports downloaded. The outcome is the percentage change in domestic deposits, and the test asks how many of the worst 10% were in the score's riskiest 10%.

| Choice | Why | Cost |
|---|---|---|
| Average ranks, not raw values | L reaches 328% of equity at one bank, and raw values would let a few banks dominate | Ranks ignore how large a loss is |
| No fitted weights | There is one crisis to learn from, so fitted weights could not be tested on another | Equal weights may be wrong |
| Treat a zero for uninsured deposits as missing unless insured deposits cover everything | The FDIC API returns blanks as 0. Comparing with the FFIEC filings showed 74 of the 77 zeros were blanks | 76 banks are left out |
| Count Silicon Valley Bank and Signature as the worst outcomes | They failed before filing a March report, and dropping them would hide the clearest runs | No percentage can be given for them |
| Leave out 36 banks in mergers or branch sales that quarter | Their deposits moved by contract | Uses 2023 information. Adding back those with a March report gives 22.2% |

The intervals come from 10,000 bootstrap samples, using the same samples for every ranking so the differences are paired. SQL (DuckDB) does the cleaning and matching, and Python does the scoring and tests.

## Limitations

- **Hindsight flatters the score.** It was designed in 2026, when everyone knew why Silicon Valley Bank failed. The freeze stops tuning but cannot undo that, so ranking the bank first proves little.
- **A design flaw holds the score back.** 416 of the 867 banks had no unrealised losses, and their low rank on L kept them out of the riskiest 10% whatever their uninsured share. They account for 38 of the 68 misses. This was found after the freeze, so the score was left alone.
- **Some reports were revised later.** The public files show only the latest version of each report, so some figures may not have been visible at the time. On the 501 banks whose reports were not updated from 8 March 2023 on, the score found 19.6% and its interval starts at 9.8%, so it does not clearly beat guessing. Size alone found 33.3% there, a gap that could also be chance (-27.5 to +2.0 points).
- **The outcome is noisy.** The 87th worst bank lost only 4.9%, which can be ordinary business. This probably pulls every ranking towards guessing. Quarter-end figures also miss money that left and came back.
- **The intervals are probably too narrow.** They treat banks as independent, but some share a parent, such as the three Charles Schwab banks.
- **It is one quarter.** Nothing here shows the score would work in another crisis, and it says nothing about any bank today.

More detail: [full results](docs/results.md), [data check](docs/data_check.md), [review against the plan](docs/review.md), [dashboard notes](tableau/README.md).

## How to run it

You need [uv](https://docs.astral.sh/uv/) and a full clone, because the freeze check reads the `score-frozen` tag.

```bash
git clone https://github.com/haykalrubiarto/bank-run-blind-test.git
cd bank-run-blind-test
uv run src/run_all.py
```

This rebuilds every result from the raw FDIC and FFIEC files in `data/raw/` and runs the tests, in about a minute. It stops if the rebuilt 2022 data or scores differ from the frozen version.

| Folder | Contents |
|---|---|
| `src/` | One script per step. `run_all.py` lists the order |
| `sql/` | Loading, cleaning and matching |
| `tests/` | Includes a check that the numbers above match `outputs/` |
| `outputs/` | Results, including every bank left out and why |

The code is under the [MIT License](LICENSE). The bank data comes from the [FDIC](https://api.fdic.gov/banks/docs/) and [FFIEC](https://cdr.ffiec.gov/public/PWS/DownloadBulkData.aspx).
