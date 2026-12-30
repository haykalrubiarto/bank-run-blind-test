"""Stage 4: test the frozen score against March 2023 outcomes, as fixed in docs/analysis_plan.md.

Writes outputs/results.csv, outputs/differences.csv and outputs/random_guessing.json.
Run: uv run src/evaluate.py
"""
import json
import math

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from data_check import OUT

SEED = 2023
DRAWS = 10_000


def load(statuses=("main", "failed")):
    banks = pd.read_csv(OUT / "outcomes.csv")
    banks = banks[banks.status.isin(statuses)]
    return banks[(banks.status == "failed") | banks.DEPDOM_MAR23.notna()]


def uninsured_share(banks):
    """U in docs/analysis_plan.md. The frozen src/score.py keeps its own copy."""
    return banks.DEPUNA / banks.DEPDOM


def hidden_loss_share(banks):
    """L in docs/analysis_plan.md: hidden bond losses as a share of equity."""
    return (banks.SCHA - banks.SCHF) / banks.EQ


def deposit_loss(banks):
    """Size of the deposit loss. Failed banks are tied as the worst, with no percentage invented."""
    return (-banks.deposit_change_pct).where(banks.status != "failed", np.inf)


def rankings(banks):
    """The score and its rivals. Higher means riskier. The second column breaks ties."""
    uninsured = uninsured_share(banks)
    return {
        "score": (banks.score, uninsured),
        "U alone": (uninsured, None),
        "size alone": (banks.ASSET, None),
    }


def positions(values, tiebreak, cert):
    """Place banks in one strict order: 0 is the riskiest. Lower CERT settles any last tie."""
    keys = [cert, -np.asarray(values, float)]
    if tiebreak is not None:
        keys.insert(1, -np.asarray(tiebreak, float))
    place = np.empty(len(cert), int)
    place[np.lexsort(keys)] = np.arange(len(cert))
    return place


def top_tenth(place):
    """Mark the first 10% of each row, rounding the count up."""
    k = math.ceil(place.shape[-1] / 10)
    chosen = np.zeros(place.shape, bool)
    np.put_along_axis(chosen, np.argsort(place, axis=-1, kind="stable")[..., :k], True, axis=-1)
    return chosen


def loss_positions(banks):
    """Place banks by deposit loss: 0 is the worst outcome."""
    return positions(deposit_loss(banks), None, banks.CERT.to_numpy())


def worst_tenth(banks):
    """Mark the run-like outflows: the worst 10% of outcomes."""
    return top_tenth(loss_positions(banks))


def riskiest_tenth(banks):
    """Mark the banks the score flags: its riskiest 10%."""
    return top_tenth(positions(*rankings(banks)["score"], banks.CERT.to_numpy()))


def capture(risk_place, loss_place):
    """Share of the worst 10% of outcomes found in the riskiest 10%."""
    worst = top_tenth(loss_place)
    return (top_tenth(risk_place) & worst).sum(-1) / worst.sum(-1)


def spearman(a, b):
    """Rank correlation, row by row. Ties share their average rank."""
    a, b = rankdata(a, axis=-1), rankdata(b, axis=-1)
    a, b = a - a.mean(-1, keepdims=True), b - b.mean(-1, keepdims=True)
    return (a * b).sum(-1) / np.sqrt((a**2).sum(-1) * (b**2).sum(-1))


def evaluate(banks):
    """Main and backup tests with bootstrap 95% intervals, plus score-minus-rival differences."""
    cert, loss = banks.CERT.to_numpy(), deposit_loss(banks).to_numpy()
    loss_place = loss_positions(banks)
    draws = np.random.default_rng(SEED).integers(len(banks), size=(DRAWS, len(banks)))

    actual, sampled = {}, {}
    for name, (values, tiebreak) in rankings(banks).items():
        values, place = values.to_numpy(), positions(values, tiebreak, cert)
        actual[name, "capture"] = capture(place, loss_place)
        actual[name, "spearman"] = spearman(values, loss)
        sampled[name, "capture"] = capture(place[draws], loss_place[draws])
        sampled[name, "spearman"] = spearman(values[draws], loss[draws])

    def row(estimate, samples):
        low, high = np.percentile(samples, [2.5, 97.5])
        return {"estimate": estimate, "low": low, "high": high}

    results = [{"ranking": n, "test": t, **row(actual[n, t], sampled[n, t])} for n, t in actual]
    differences = [
        {"comparison": f"score minus {n}", "test": t,
         **row(actual["score", t] - actual[n, t], sampled["score", t] - sampled[n, t])}
        for n, t in actual if n != "score"]
    size = {"banks": len(banks), "worst_10pct": math.ceil(len(banks) / 10)}
    return pd.DataFrame(results).assign(**size), pd.DataFrame(differences).assign(**size)


def random_guessing(banks):
    """Capture from 10,000 random orders, to show how lucky guessing can get."""
    loss_place = loss_positions(banks)
    rng = np.random.default_rng(SEED)
    shares = np.array([capture(rng.permutation(len(banks)), loss_place) for _ in range(DRAWS)])
    low, high = np.percentile(shares, [2.5, 97.5])
    return {"average": shares.mean(), "low": low, "high": high}


def main():
    main_set = load()
    everyone = load(("main", "failed", "deal"))
    samples = {
        "main result": main_set,
        "without failed banks": load(("main",)),
        "with merger and acquisition banks": everyone,
        "filings updated before 8 March 2023": main_set[main_set.updated_before_stress],
    }
    results, differences = zip(*(evaluate(b) for b in samples.values()))
    for tables, name in ((results, "results"), (differences, "differences")):
        table = pd.concat(tables, keys=samples, names=["sample"]).reset_index(level=0)
        table.to_csv(OUT / f"{name}.csv", index=False, float_format="%.4f")
        print(table.round(3).to_string(index=False), "\n")

    chance = random_guessing(main_set)
    (OUT / "random_guessing.json").write_text(json.dumps(chance, indent=2) + "\n")
    print("Random guessing:", chance)


if __name__ == "__main__":
    main()
