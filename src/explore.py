"""Stage 4: why did the score hit and miss? EXPLORATORY.

Chosen after seeing the results, so these explain the test but are not part of it.
Writes outputs/exploratory.json and outputs/hits_and_misses.csv.
Run: uv run src/explore.py
"""
import json

from data_check import OUT, load_fdic, load_ffiec
from evaluate import (capture, hidden_loss_share, load, loss_positions, positions, rankings,
                      riskiest_tenth, top_tenth, uninsured_share, worst_tenth)

# The six most-affected banks named by Kelly and Rose (Chicago Fed WP 2025-04)
SIX = {"Silvergate": 27330, "Silicon Valley Bank": 24735, "Signature": 57053,
       "First Republic": 59017, "PacWest": 24045, "Western Alliance": 57512}
# Available-for-sale bonds. Their losses are already deducted from equity.
AFS = {"afs_cost": ("RCB", "1772"), "afs_fair": ("RCB", "1773")}


def main():
    banks = load()
    cert = banks.CERT.to_numpy()
    ranks = {name: positions(*r, cert) for name, r in rankings(banks).items()}
    outcome = loss_positions(banks)

    afs = load_ffiec(AFS)[0].merge(load_fdic()[0].set_index("RSSDID")[["CERT"]],
                                   left_index=True, right_index=True)
    banks = banks.assign(
        U=uninsured_share(banks), L=hidden_loss_share(banks),
        score_position=ranks["score"] + 1, outcome_position=outcome + 1,
        flagged=riskiest_tenth(banks), run_like=worst_tenth(banks),
    ).merge(afs[["CERT", "afs_cost", "afs_fair"]], on="CERT", validate="1:1")
    banks["afs_loss_to_equity"] = (banks.afs_cost - banks.afs_fair) / banks.EQ

    no_htm = banks.SCHA == 0
    missed = banks.run_like & ~banks.flagged
    big = (banks.status == "failed") | (banks.deposit_change_pct <= -10)
    facts = {
        "banks": len(banks),
        "ten_percent_is": int(banks.run_like.sum()),
        "caught": int((banks.run_like & banks.flagged).sum()),
        "missed": int(missed.sum()),
        "smallest_loss_in_worst_10pct": round(banks[banks.run_like].deposit_change_pct.max(), 2),
        "median_deposit_change_pct": round(banks.deposit_change_pct.median(), 2),
        "lowest_flagged_score": banks[banks.flagged].score.min(),
        "highest_score_without_htm_bonds": banks[no_htm].score.max(),
        "banks_without_htm_bonds": int(no_htm.sum()),
        "missed_without_htm_bonds": int((missed & no_htm).sum()),
        "L_alone_capture": round(float(capture(positions(banks.L, banks.U, cert), outcome)), 4),
        "fell_10pct_or_failed": int(big.sum()),
        "fell_10pct_or_failed_caught_by": {
            name: int(top_tenth(place)[big].sum()) for name, place in ranks.items()},
        "six_most_affected_positions": {
            name: int(banks.loc[banks.CERT == c, "score_position"].iloc[0]) for name, c in SIX.items()},
    }
    (OUT / "exploratory.json").write_text(json.dumps(facts, indent=2) + "\n")
    columns = ["CERT", "NAME", "STALP", "ASSET", "DEPDOM", "U", "L", "afs_loss_to_equity", "score",
               "score_position", "outcome_position", "status", "deposit_change_pct", "flagged", "run_like"]
    banks[banks.flagged | banks.run_like].sort_values("outcome_position")[columns].to_csv(
        OUT / "hits_and_misses.csv", index=False, float_format="%.4f")
    print(json.dumps(facts, indent=2))


if __name__ == "__main__":
    main()
