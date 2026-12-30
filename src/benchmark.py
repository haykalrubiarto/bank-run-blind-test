"""Stage 4: "best case with hindsight". Models that learn from the 2023 outcomes.

The frozen score never sees those outcomes, so this is not a fair race.
Writes outputs/benchmark.csv.
Run: uv run src/benchmark.py
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from data_check import OUT
from evaluate import (SEED, capture, hidden_loss_share, load, loss_positions, positions, rankings,
                      top_tenth, uninsured_share)

REPEATS = 20

MODELS = {
    "logistic regression": make_pipeline(StandardScaler(), LogisticRegression()),
    "random forest": RandomForestClassifier(
        n_estimators=500, min_samples_leaf=10, random_state=SEED, n_jobs=-1),
}


def features(banks):
    """End-2022 values only."""
    return pd.DataFrame({
        "U": uninsured_share(banks),
        "L": hidden_loss_share(banks),
        "log_assets": np.log(banks.ASSET),
        "equity_share": banks.EQ / banks.ASSET,
        "htm_share": banks.SCHA / banks.ASSET,
    })


def main():
    banks = load()
    cert = banks.CERT.to_numpy()
    loss_place = loss_positions(banks)
    target = top_tenth(loss_place)

    rows = [{"ranking": name, "learns_from_2023": False,
             "capture": capture(positions(*ranking, cert), loss_place)}
            for name, ranking in rankings(banks).items()]
    for name, model in MODELS.items():
        shares = []
        for repeat in range(REPEATS):
            folds = StratifiedKFold(5, shuffle=True, random_state=SEED + repeat)
            risk = cross_val_predict(model, features(banks), target, cv=folds,
                                     method="predict_proba")[:, 1]
            shares.append(capture(positions(risk, None, cert), loss_place))
        rows.append({"ranking": name, "learns_from_2023": True, "capture": np.mean(shares),
                     "lowest_repeat": min(shares), "highest_repeat": max(shares)})

    table = pd.DataFrame(rows).assign(banks=len(banks))
    table.to_csv(OUT / "benchmark.csv", index=False, float_format="%.4f")
    print(table.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
