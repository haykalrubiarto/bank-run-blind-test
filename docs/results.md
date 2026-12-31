# Stage 4: results

**In one sentence:** the frozen score found 19 of the 87 worst run-like outflows (22%, against about 10% for guessing), but uninsured deposits alone found 24, so adding hidden bond losses did not help.

Every number comes from a file in `outputs/`. The rules were fixed at the tag `score-frozen`.

## Banks tested

| Status | Banks |
|---|---|
| Ordinary banks with a March 2023 report | 865 |
| Failed by 31 March 2023 (Silicon Valley Bank, Signature) | 2 |
| **Main result** | **867** |
| Left out: merger, acquisition or branch sale that quarter | 36 |

No other bank lacks a March report. All 38 special cases are named in `outputs/left_out_of_main.csv`. The worst 10% is 87 banks.

## A and B. Main test, backup test and rivals

Share of the worst 10% found in each ranking's riskiest 10%, with bootstrap 95% intervals (`results.csv`):

| Ranking | Found | Share | 95% interval | Spearman | 95% interval |
|---|---|---|---|---|---|
| **Frozen score** | 19 of 87 | 21.8% | 13.8% to 28.7% | 0.15 | 0.08 to 0.21 |
| U alone | 24 of 87 | 27.6% | 19.5% to 36.8% | 0.13 | 0.06 to 0.20 |
| Size alone | 19 of 87 | 21.8% | 13.8% to 31.0% | 0.08 | 0.01 to 0.14 |
| Random, 10,000 tries | | 10.0% | 4.6% to 16.1% | | |

Score minus rival (`differences.csv`):

| Comparison | Share found | 95% interval |
|---|---|---|
| Score minus U alone | -5.7 points | -16.1 to +2.3 |
| Score minus size alone | 0.0 points | -11.5 to +10.3 |

By the rules fixed in advance:

- The score **beats random**: its interval starts above 10%.
- We **cannot tell it apart** from U alone or size alone: both intervals include zero.
- A Spearman correlation of 0.15 is weak.

### Extra checks

| Version | Banks | Score | 95% interval | U alone | Size alone |
|---|---|---|---|---|---|
| Main result | 867 | 21.8% | 13.8% to 28.7% | 27.6% | 21.8% |
| Without failed banks | 865 | 20.7% | 12.6% to 27.6% | 25.3% | 19.5% |
| With merger and acquisition banks | 893 | 22.2% | 13.3% to 28.9% | 26.7% | 22.2% |
| Filings last updated before 8 March 2023 | 501 | 19.6% | 9.8% to 31.4% | 23.5% | 33.3% |

**The last row is a warning.** Using only filings that were not updated later, the score's interval dips just below 10%, so it does not beat random by our rule. The estimate barely moves; the interval is wider because there are fewer banks.

Size alone found the most in that row. The score minus size alone is -13.7 points, with an interval from -27.5 to +2.0, so we cannot tell them apart.

The backup test (Spearman) for the same versions, with 95% intervals:

| Version | Score | U alone | Size alone |
|---|---|---|---|
| Main result | 0.15 (0.08 to 0.21) | 0.13 (0.06 to 0.20) | 0.08 (0.01 to 0.14) |
| Without failed banks | 0.14 (0.08 to 0.21) | 0.12 (0.05 to 0.19) | 0.07 (0.00 to 0.14) |
| With merger and acquisition banks | 0.14 (0.07 to 0.20) | 0.13 (0.06 to 0.19) | 0.05 (-0.02 to 0.12) |
| Filings last updated before 8 March 2023 | 0.15 (0.06 to 0.23) | 0.11 (0.01 to 0.20) | 0.10 (0.01 to 0.19) |

Across both tests and all four versions, only one score-minus-rival interval excludes zero: with merger and acquisition banks, the score leads size alone on the backup test by 0.09 (0.01 to 0.17). All the differences are in `differences.csv`.

## C. Best case with hindsight

These models learn from 2023 outcomes, which the frozen score never sees (`benchmark.csv`).

| Model | Average share found | Range over 20 repeats |
|---|---|---|
| Logistic regression | 24.4% | 20.7% to 27.6% |
| Random forest | 25.2% | 19.5% to 29.9% |

Even with hindsight, two standard models did no better than U alone. This suggests that these five balance-sheet measures hold limited information about who lost deposits.

## D. Hits and misses

Full list: `outputs/hits_and_misses.csv`. This section was explored **after** seeing the results.

**Hits.** Positions out of 867: Silicon Valley Bank 1st, First Republic 8th (-41%), Northern Trust 13th (-18%), Signature 22nd, CommerceWest Bank 43rd (-23%).

**A design flaw covers more than half the misses.** The lowest flagged score is 717. A bank with no hidden losses cannot score above 562, because it gets a low rank on L. So these banks could never be flagged, however many uninsured deposits they had:

| Banks with no hidden losses | Banks | Misses |
|---|---|---|
| No held-to-maturity bonds | 358 | 33 |
| Bonds worth at least their book value | 58 | 5 |
| **Total** | **416 of 867** | **38 of 68** |

Another 92 banks had hidden losses too small to reach 717 even with the highest uninsured share. In all, 508 banks (59%) were out of reach, including 47 of the 68 misses.

| Biggest misses | Change | Position | What the evidence shows |
|---|---|---|---|
| Silvergate | -76% | 310 | No held-to-maturity bonds. Its run began in November 2022 after FTX failed ([Kelly and Rose](https://www.chicagofed.org/publications/working-papers/2025/2025-04)), so its year-end report already showed the damage. The [Fed's inspector general](https://oig.federalreserve.gov/reports/board-review-silvergate-sep2023.htm) blamed its concentration in crypto customers, which the score cannot see. |
| BNY Mellon Trust Co | -48% | 817 | Only $2 million of domestic deposits, so a tiny dollar move is a huge percentage. |
| Bank of America California | -27% | 853 | Only 3% uninsured. A subsidiary of a large group. Cause not found. |
| Wells Fargo South Central | -26% | 798 | Only 16% uninsured. A subsidiary of a large group. Cause not found. |
| National Bank of Indianapolis | -20% | 288 | 65% uninsured but no held-to-maturity bonds. Its available-for-sale losses, already taken out of equity, equalled 57% of what was left. Cause not found. |
| Three Charles Schwab banks | -19%, -10%, -10% | 433, 293, 426 | Very high L but mostly insured deposits. Schwab [reported](https://www.sec.gov/Archives/edgar/data/0000316709/000031670923000022/a1q23exhibit991_033123.htm) clients moving cash to other products. |
| Pacific Western | -17% | 102 | A near miss; the cutoff was 87. Known for venture capital business. |

**Many "worst" outcomes were small.** The 87th worst bank lost only 4.9%, and the median bank gained 0.2%. Only 25 banks failed or lost 10% or more. The score flagged 8 of them, U alone 11 and size alone 9.

**L on its own** found 17.2%.

## E. Stress test

Taking hidden bond losses out of equity, for all 903 scored banks (`stress_summary.json`, `stress_test.csv`):

- Total hidden loss: $337.2 billion.
- Five banks fall to zero or below: three Charles Schwab banks, Republic Bank (PA) and USAA Federal Savings Bank.
- Silicon Valley Bank falls from 7.4% of assets to 0.15%.
- Banks with equity below 5% of assets rise from 32 to 56.

This ignores tax and hedges, and is **not a forecast of failure**. None of the five banks at or below zero failed that quarter.

## F. Compared with published research

| Source | What it says | Our result |
|---|---|---|
| [Jiang, Matvos, Piskorski and Seru](https://www.nber.org/papers/w31048) (abstract and summaries read, not the full paper) | Losses and uninsured funding together made banks fragile. SVB's losses were not unusual; its uninsured funding was. | This is the idea behind our score. It ranked SVB first, but the combination did not beat U alone. |
| [Cipriani, Eisenbach and Kovner](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr1104.pdf), New York Fed | Payments data show 22 bank runs. Uninsured deposits predict them; held-to-maturity losses alone do not. | Agrees with ours: U did at least as well without L. |
| [Kelly and Rose](https://www.chicagofed.org/publications/working-papers/2025/2025-04), Chicago Fed WP 2025-04 | Questions the standard explanation. Venture capital and crypto business models explain the runs better than balance-sheet measures. | Partly agrees. Of the six banks they name as most affected, we flagged four and missed two: Pacific Western (102nd) and Silvergate (310th). |

These papers study runs over days. We study the change over a whole quarter.

## What a sceptic would attack

1. **Hindsight.** The formula comes from the 2023 story. Ranking SVB first proves little.
2. **It loses to something simpler.** U alone found more, though the gap could be chance.
3. **The formula cannot flag the 48% of banks with no hidden losses.** Counting banks whose losses were too small, 59% were out of reach. That is a design mistake, found only after the freeze.
4. **The outcome is noisy.** A 5% quarterly fall is often ordinary business, not a run.
5. **Revised filings.** On unrevised filings, the score does not clearly beat guessing.

## Changes from the plan

- No planned test was changed or dropped.
- Added after seeing the results, and exploratory: all of section D, and the comparison with Kelly and Rose's six banks in section F (`src/explore.py`).
- The score was **not** changed after the design flaw was found.
- Corrections made after publishing are listed in [review.md](review.md).
