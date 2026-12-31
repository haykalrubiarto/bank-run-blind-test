# Bank Run Blind Test

**Could end-2022 bank reports have shown which US banks would lose the most deposits in early 2023?**

**Partly.** A simple score, frozen before looking at any 2023 deposit data, caught 19 of the 87 worst run-like outflows. That is about twice what guessing would catch, but the share of uninsured deposits did at least as well on its own.

**[Explore the interactive dashboard](https://public.tableau.com/app/profile/haykal.rubiarto/viz/bank_run_blind_test/Blindtest)**, where you can look up any of the 903 scored banks.

![Fragility score against deposit change for 867 US banks](outputs/signature_chart.png)

## Three findings

1. **The score beat guessing.** It found 21.8% of the worst outflows (95% interval 13.8% to 28.7%); guessing finds about 10%.
2. **It did not beat simpler rankings.** Uninsured deposits alone found 27.6%, but the interval for the difference runs from -16.1 to +2.3 points, so we cannot tell them apart. We cannot tell the score apart from size alone either: ranking banks by assets also caught 19 of the 87.
3. **Hindsight barely improved it.** Two machine learning models trained on the 2023 outcomes found 24.4% and 25.2%.

**One weak spot:** on the 501 banks whose reports were not updated after the stress began, the score's interval starts at 9.8%, so it does not clearly beat guessing there. Ranking by size alone found 33.3% there, against 19.6% for the score. That gap could be chance too: its interval runs from -27.5 to +2.0 points.

## Who could use it

Bank supervisors, treasury teams and credit analysts, as a first filter for which banks to read about. It is not a prediction tool: it missed 68 of the 87.

## Method

1. Take the 31 December 2022 reports of FDIC-insured banks with $1 billion or more in assets, from the [FDIC](https://api.fdic.gov/banks/docs/), and check them against the FFIEC filings. 903 banks have the data needed.
2. Score each bank as the average of two ranks: **U**, uninsured deposits as a share of domestic deposits, and **L**, hidden losses on held-to-maturity bonds as a share of equity.
3. Freeze the score and [the rules](docs/analysis_plan.md) at the git tag `score-frozen`.
4. Only then open the 31 March 2023 reports. "Run-like outflows" are the worst 10% of deposit changes among 867 banks, counting the two that failed as worst. The 36 banks in mergers or branch sales that quarter are left out of the main result.

More: [about the dashboard](tableau/BUILD_GUIDE.md) · [full results](docs/results.md) · [data check](docs/data_check.md) · [review against the plan](docs/review.md)

## Limits

- The test was designed in 2026 with the outcome known. The freeze stops tuning but cannot remove hindsight.
- Quarter-end data misses money that moved within the quarter.
- Deposits fall for many reasons. The 87th worst bank lost only 4.9%.
- The formula has a design flaw: 416 of the 867 banks had no hidden losses, so they could never be flagged. That includes the 358 banks with no held-to-maturity bonds. This was found after the freeze, so the score was left alone.
- The score describes 2022 and says nothing about any bank today.

## Rerun it

Needs [uv](https://docs.astral.sh/uv/) and a full clone, because the freeze check reads the `score-frozen` tag. The raw FDIC and FFIEC files are in `data/raw/`, so nothing is downloaded from either site. This rebuilds every result and runs the tests:

```bash
git clone https://github.com/haykalrubiarto/bank-run-blind-test.git
cd bank-run-blind-test
uv run src/run_all.py
```

Banks can still amend old filings, so a fresh download may not match the saved one. If the rebuilt 2022 data ever differs from the frozen version, the script stops and says so.
