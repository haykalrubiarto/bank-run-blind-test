"""Stage 3: the fragility score. Uses end-2022 data only.

Writes outputs/scores_2022.csv.
Run: uv run src/score.py
"""
import pandas as pd

from data_check import OUT, ROOT

SCORE_FIELDS = ["DEPUNA", "DEPDOM", "SCHA", "SCHF", "EQ"]


def check_inputs(banks):
    """Stop if the score would see anything except five valid end-2022 fields."""
    if sorted(banks.columns) != sorted(SCORE_FIELDS):
        raise ValueError(f"The score may only use {SCORE_FIELDS}, got {list(banks.columns)}")
    if banks.isna().any(axis=None):
        raise ValueError("Missing values must be removed before scoring")
    if (banks.EQ <= 0).any() or (banks.DEPDOM <= 0).any():
        raise ValueError("Equity and domestic deposits must be above zero")


def fragility_score(banks):
    """Score each bank by how fragile it looked at the end of 2022.

    U     = DEPUNA / DEPDOM         share of deposits that are uninsured
    L     = (SCHA - SCHF) / EQ      hidden bond losses as a share of equity
    Score = (rank of U + rank of L) / 2

    banks:   DataFrame with one row per bank and the columns in SCORE_FIELDS.
    returns: Series with the same index as banks. Higher means more fragile.

    The lowest value gets rank 1. Tied banks share their average rank.
    """
    check_inputs(banks)
    uninsured_share = banks.DEPUNA / banks.DEPDOM
    hidden_loss = (banks.SCHA - banks.SCHF) / banks.EQ
    return (uninsured_share.rank() + hidden_loss.rank()) / 2


def main():
    banks = pd.read_csv(ROOT / "data" / "clean" / "banks_2022.csv")
    banks["score"] = fragility_score(banks[SCORE_FIELDS])
    banks[["CERT", "NAME", "score"]].to_csv(OUT / "scores_2022.csv", index=False)
    print(f"Scored {len(banks)} banks")


if __name__ == "__main__":
    main()
