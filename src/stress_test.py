"""Stage 4: equity left after recognising hidden bond losses at the end of 2022.

Ignores tax and hedges. Not a forecast of failure, and it does not feed the score.
Writes outputs/stress_test.csv and outputs/stress_summary.json.
Run: uv run src/stress_test.py
"""
import json

import pandas as pd

from data_check import OUT


def stress(banks):
    hidden_loss_usd_thousands = banks.SCHA - banks.SCHF
    return banks.assign(
        hidden_loss_usd_thousands=hidden_loss_usd_thousands,
        equity_pct=100 * banks.EQ / banks.ASSET,
        adjusted_equity=banks.EQ - hidden_loss_usd_thousands,
        adjusted_equity_pct=100 * (banks.EQ - hidden_loss_usd_thousands) / (banks.ASSET - hidden_loss_usd_thousands),
    )


def main():
    banks = stress(pd.read_csv(OUT / "outcomes.csv")).sort_values("adjusted_equity_pct")
    columns = ["CERT", "NAME", "ASSET", "EQ", "hidden_loss_usd_thousands", "equity_pct",
               "adjusted_equity", "adjusted_equity_pct", "status", "deposit_change_pct"]
    banks[columns].to_csv(OUT / "stress_test.csv", index=False, float_format="%.4f")

    summary = {
        "banks": len(banks),
        "total_hidden_loss_usd_bn": round(banks.hidden_loss_usd_thousands.sum() / 1e6, 1),
        "adjusted_equity_zero_or_below": int((banks.adjusted_equity <= 0).sum()),
        "names_zero_or_below": banks[banks.adjusted_equity <= 0].NAME.tolist(),
        "below_2pct_before": int((banks.equity_pct < 2).sum()),
        "below_2pct_after": int((banks.adjusted_equity_pct < 2).sum()),
        "below_5pct_before": int((banks.equity_pct < 5).sum()),
        "below_5pct_after": int((banks.adjusted_equity_pct < 5).sum()),
        "median_equity_pct_before": round(banks.equity_pct.median(), 2),
        "median_equity_pct_after": round(banks.adjusted_equity_pct.median(), 2),
    }
    (OUT / "stress_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    print(banks[columns].head(12).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
