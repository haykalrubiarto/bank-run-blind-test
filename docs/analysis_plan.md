# Analysis plan

**Status: approved and frozen on 30 December 2026** at the git tag `score-frozen`. No 2023 deposit data was downloaded or opened before that tag. Later changes are listed as deviations, never made silently.

## Question

Using only end-2022 bank reports, could you have spotted which US banks would lose the most deposits in early 2023?

## The score

For each bank, from its 31 December 2022 report:

- U = DEPUNA / DEPDOM: the share of deposits above the insurance limit. These depositors have a reason to run.
- L = (SCHA - SCHF) / EQ: hidden losses on held-to-maturity bonds, as a share of equity. This is a possible trigger.
- Score = (rank of U + rank of L) / 2. Higher means more fragile.

Rules:

- **Banks ranked:** all 903 in `data/clean/banks_2022.csv`, once. Ranks are not recalculated when a test uses fewer banks.
- **Ties in U or L:** tied banks share their average rank. 368 banks have L of exactly zero, so this matters.
- **Missing values:** a bank missing any score field is left out, not filled in. A reported zero for DEPUNA counts as missing unless insured deposits cover all domestic deposits.
- **Zero or negative equity:** left out, because L would lose its meaning.
- All 86 large insured banks left out are named in `outputs/excluded_banks.csv`.

## The outcome

Percentage change in DEPDOM from 31 December 2022 to 31 March 2023. The worst 10% of outcomes are called **run-like outflows**. Deposits also fall for ordinary reasons, so this does not prove a run.

## Which banks count in the main result

Rules apply in this order. The first that fits wins.

1. **Failed by 31 March 2023 with no March report.** On the FDIC list these are Silicon Valley Bank (10 March) and Signature Bank (12 March). They count as the worst outcomes, tied, with no percentage invented. This rule comes first because the FDIC also records both as parties to assisted mergers.
2. **Merger or acquisition effective 1 January to 31 March 2023.** Flagged and left out of the main result, because deposits moved by contract. Source: FDIC BankFind history events 216, 221, 223, 224, 810 and 811 (whole banks) and 712 and 722 (branches bought or sold), matching the bank as buyer, seller or survivor. Internal reorganisations with no deposit transfer (820) are not flagged.
3. **No March report for any other reason.** Left out, listed by name and explained.
4. **Everyone else** is in the main result.

## Tests

With n banks in a test, "10%" means n / 10 rounded up.

- **Main test:** the share of the worst 10% of outcomes that the score placed in its riskiest 10%. Random guessing gets about 10%.
- **Backup test:** Spearman rank correlation between the score and the size of the deposit loss. Positive means the score points the right way.
- **Ties at a 10% cutoff:** for the score, higher U goes first, then lower CERT. For outcomes and rivals, lower CERT goes first. CERT is only an ID number, so this favours nobody.

**Uncertainty:** 95% intervals from 10,000 bootstrap samples (banks redrawn with replacement, seed 2023, 2.5th to 97.5th percentile). The 10% groups are picked again in each sample.

**Rivals:**

| Rival | Ranking |
|---|---|
| Random | Random order, 10,000 times |
| U alone | Higher U is riskier |
| Size alone | Larger ASSET is riskier |

**How results will be worded, whatever they are:**

- The score "beats random" only if the lower end of its main-test interval is above 10%.
- The score "beats" U alone or size alone only if the 95% interval for the difference, using the same bootstrap samples for both, is entirely above zero. If the interval includes zero, the README says we cannot tell them apart.

## Extra checks

Each repeats the main and backup tests with one change. None replaces the main result.

1. Without the failed banks.
2. With the merger and acquisition banks that filed a March report.
3. **Only filings last updated before 8 March 2023** (523 of the 903 banks, before the rules above). Both official sources show only the latest version of each filing, so later ones may contain corrections nobody could have seen. Agreed on 30 December 2026.

## Machine learning benchmark

Label: **best case with hindsight.** These models learn from 2023 outcomes; the frozen score does not.

- **Target:** run-like outflow or not, on the main-result banks.
- **Features, end-2022 only:** U, L, log(ASSET), EQ / ASSET, SCHA / ASSET.
- **Models:** logistic regression on standardised features (scikit-learn defaults) and a random forest (500 trees, at least 10 banks per leaf). No tuning.
- **Judged by:** 5-fold stratified cross-validation, repeated 20 times. Every bank is scored by a model that never saw it. The main-test share is calculated for each repeat, then averaged.

## Stress test

Descriptive only; it does not feed the score.

- Adjusted equity = EQ - (SCHA - SCHF)
- Adjusted equity ratio = adjusted equity / (ASSET - (SCHA - SCHF))

It ignores tax and hedges, and is not a forecast of failure.

## Limits known in advance

- This backtest was designed in 2026 with the outcome of the 2023 stress already known. The freeze stops tuning but cannot remove hindsight.
- Quarter-end figures miss money that left and came back within the quarter.
- Outflows have several causes.
- L covers held-to-maturity bonds only. Losses on available-for-sale bonds are already deducted from EQ.
- Leaving out banks with missing DEPUNA mostly removes banks just above $1 billion.
- The score describes 2022 and says nothing about any bank today.
