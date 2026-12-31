# Stage 1: data check

**Verdict: the end-2022 data supports the project, with one real weakness.** 903 banks have everything the score needs. The weakness is timing: 380 of those 903 reports were last updated on or after 8 March 2023, so some figures may differ from what a reader could have seen before the bank stress.

No 2023 deposit data was downloaded or opened. Counts come from `outputs/data_check.json`, written by `src/data_check.py`.

## Sources

| Source | Used for | Version downloaded |
|---|---|---|
| [FDIC BankFind API](https://api.fdic.gov/banks/docs/), no key needed | Main data | Index `risview_20261119164126` |
| [FFIEC bulk Call Report file](https://cdr.ffiec.gov/public/PWS/DownloadBulkData.aspx), 12/31/2022 only | Second official source | As of 15 September 2026 |

Both publish the same bank filings (Call Reports). Agreement shows the FDIC copied the filings correctly. It does not show that the banks filled them in correctly.

## Fields

Amounts are in thousands of dollars. Definitions come from the FDIC [field list](https://api.fdic.gov/banks/docs/risview_properties.yaml) and its reference workbook, "All Financial Reports.xlsx".

| Field | Meaning | FFIEC item |
|---|---|---|
| CERT | FDIC certificate number. Used to identify banks, because names repeat | |
| ASSET | Total assets | 2170 |
| DEPDOM | Deposits in domestic offices | 2200 |
| DEPUNA | Bank's own estimate of uninsured deposits | 5597 |
| SCHA | Held-to-maturity securities at book value (amortised cost) | 1754 |
| SCHF | The same securities at fair value | 1771 |
| EQ | Total bank equity | 3210 |

## Counts

| Step | Banks |
|---|---|
| Institutions of any size | 4,773 |
| $1 billion or more in assets | 999 |
| ...and FDIC-insured | 989 |
| Remove insured US branches of foreign banks (no equity reported) | -8 |
| Remove missing uninsured deposits | -76 |
| Remove zero or negative equity | -2 |
| **Usable for the score** | **903** |

- **Duplicates:** none by CERT.
- **Missing values:** only EQ is blank in the FDIC data, for the 8 foreign branches.
- **Negative equity:** Union County Savings Bank (NJ) and Citizens State Bank (TX, CERT 12501).

## Suspicious zeros

77 insured banks show zero uninsured deposits.

- **74 are blanks.** FFIEC shows no value; the FDIC API turned it into 0. The [reporting instructions](https://www.fdic.gov/resources/bankers/call-reports/crinst-051/2020/2020-06-051-rc-o.pdf) (page RC-O-15, footnote 1) explain why this can happen: the $1 billion test generally uses assets on 30 June of the *previous* year, so a bank that grew past $1 billion later need not report yet.
- **2 are contradicted by the bank's own report.** Benchmark Community Bank and Abington Bank reported 0, yet list $390 million and $447 million in non-retirement accounts above $250,000. Treated as missing.
- **1 is genuine.** Ameriprise Bank's insured deposits equal its total domestic deposits.

**Rule:** a zero counts as missing unless insured deposits (DEPINS) cover all domestic deposits. This gives the 76 banks in `outputs/uninsured_not_reported.csv`; 71 of them have under $1.5 billion in assets, so the loss falls mostly on the smallest banks.

Zeros in SCHA are different: FFIEC shows them as reported totals, so they mean the bank holds no such securities.

## Three banks checked against FFIEC

I read the individual FFIEC filings for these banks. All six amounts match exactly. $ thousands:

| | Silicon Valley Bank | Signature Bank | First Republic |
|---|---|---|---|
| CERT | 24735 | 57053 | 59017 |
| ASSET | 209,026,000 | 110,363,650 | 212,638,872 |
| DEPDOM | 161,479,000 | 88,612,911 | 176,436,706 |
| DEPUNA | 151,592,000 | 79,458,961 | 119,470,758 |
| SCHA | 91,327,000 | 7,780,398 | 28,358,907 |
| SCHF | 76,168,000 | 7,018,201 | 23,587,503 |
| EQ | 15,456,000 | 8,013,101 | 17,445,927 |
| Filing last updated | 16 Feb 2023 | 28 Feb 2023 | 27 Feb 2023 |

The same six fields also match for all 981 large insured banks that appear in both sources.

## Problems to carry forward

1. **Revised filings.** Both sources show each filing's latest version. 380 of 903 usable filings were last updated on or after 8 March 2023, the day SVB announced its losses. The date does not say what changed. It matters because in July 2023 the FDIC [told banks](https://www.fdic.gov/news/financial-institution-letters/2023/fil23037.html) that had understated uninsured deposits to amend their reports. I found no download of the original versions.
2. **Many ties.** 368 of the 903 banks hold no held-to-maturity securities, so their hidden loss L is exactly zero. For them, the score depends on uninsured deposits alone.
3. **One ratio above 100%.** State Street reports more uninsured deposits than domestic deposits. The FFIEC values match, so this is not a download error.

4. **One tiny mismatch.** First Federal Bank (FL) reports $0 of held-to-maturity securities at book value but $17,000 at fair value. FFIEC shows the same. It stays in as reported, because the effect on its L is negligible.

## Proposed smallest change

Keep the data, score and bank list as planned. Add one check to the analysis plan before the freeze: repeat the main test using only the 523 banks whose filings were last updated before 8 March 2023. If the two results disagree, say so.

## Rerun

```bash
uv run src/data_check.py
uv run src/clean.py
uv run pytest
```

This uses the raw files saved in `data/raw/`. `src/fetch_2022.py` downloaded them; running it again replaces them with the latest version, which may differ because banks can still amend old filings.
