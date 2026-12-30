"""Stage 5: tidy files for the Tableau dashboard described in tableau/BUILD_GUIDE.md.

Writes tableau/banks.csv (one row per scored bank) and tableau/comparison.csv.
Run: uv run src/tableau_export.py
"""
import pandas as pd

from data_check import OUT, ROOT
from evaluate import deposit_loss, load, positions, rankings, top_tenth
from stress_test import stress


def main():
    main_set = load()
    cert = main_set.CERT.to_numpy()
    flagged = top_tenth(positions(*rankings(main_set)["score"], cert))
    worst = top_tenth(positions(deposit_loss(main_set), None, cert))
    groups = pd.Series("Other", index=cert)
    groups[flagged & ~worst] = "Flagged, but not in worst 10%"
    groups[worst & ~flagged] = "Worst 10%, missed"
    groups[worst & flagged] = "Worst 10%, caught"

    banks = stress(pd.read_csv(OUT / "outcomes.csv"))
    uninsured = banks.DEPUNA / banks.DEPDOM
    tidy = pd.DataFrame({
        "Bank": banks.NAME + " (" + banks.CITY + ", " + banks.STALP + ", " + banks.CERT.astype(str) + ")",
        "FDIC certificate": banks.CERT,
        "Name": banks.NAME,
        "State": banks.STALP,
        "Assets ($ billion)": banks.ASSET / 1e6,
        "Domestic deposits, Dec 2022 ($ billion)": banks.DEPDOM / 1e6,
        "Uninsured share of deposits (%)": 100 * uninsured,
        "Hidden bond loss as share of equity (%)": 100 * banks.hidden_loss / banks.EQ,
        "Fragility score": banks.score,
        "Fragility position (1 = most fragile)": positions(banks.score, uninsured, banks.CERT.to_numpy()) + 1,
        "Equity (% of assets)": banks.equity_pct,
        "Equity after hidden losses (% of assets)": banks.adjusted_equity_pct,
        "Deposit change, Q1 2023 (%)": banks.deposit_change_pct,
        "Status": banks.status.map({
            "main": "In main result", "failed": "Failed, no March report",
            "deal": "Left out: merger or branch sale"}),
        "Result group": banks.CERT.map(groups).fillna("Not in main result"),
    })
    assert tidy.Bank.is_unique and tidy.Status.notna().all()
    folder = ROOT / "tableau"
    folder.mkdir(exist_ok=True)
    tidy.round(4).to_csv(folder / "banks.csv", index=False)

    results = pd.read_csv(OUT / "results.csv")
    results = results[(results["sample"] == "main result") & (results.test == "capture")]
    hindsight = pd.read_csv(OUT / "benchmark.csv").query("learns_from_2023")
    comparison = pd.concat([
        pd.DataFrame({"Ranking": results.ranking.map({
                          "score": "Frozen score", "U alone": "Uninsured share alone", "size alone": "Size alone"}),
                      "Share of worst 10% found (%)": 100 * results.estimate,
                      "Low (%)": 100 * results.low, "High (%)": 100 * results.high,
                      "Type": "Uses 2022 data only"}),
        pd.DataFrame([{"Ranking": "Random guessing", "Share of worst 10% found (%)": 10.0,
                       "Type": "Uses 2022 data only"}]),
        pd.DataFrame({"Ranking": hindsight.ranking.str.capitalize(),
                      "Share of worst 10% found (%)": 100 * hindsight.capture,
                      "Type": "Best case with hindsight"}),
    ])
    comparison.round(2).to_csv(folder / "comparison.csv", index=False)
    print(tidy["Result group"].value_counts().to_string())
    print(comparison.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
