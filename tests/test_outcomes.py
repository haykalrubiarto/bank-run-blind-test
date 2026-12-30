import json

import duckdb
import pandas as pd

from clean import CLEAN, run_sql
from data_check import OUT
from score import SCORE_FIELDS, fragility_score


def test_status_order(tmp_path, monkeypatch):
    """Failure beats a merger flag, a merger flag beats a missing report, and none is dropped."""
    for folder in ("data/raw", "data/clean", "outputs"):
        (tmp_path / folder).mkdir(parents=True)

    def save(name, rows):
        (tmp_path / "data/raw" / name).write_text(json.dumps({"data": [{"data": r} for r in rows]}))

    save("fdic_20230331.json", [{"CERT": 1, "DEPDOM": 90}, {"CERT": 3, "DEPDOM": 150}])
    save("failures_2023q1.json", [{"CERT": 2}])
    event = {"CHANGECODE": 811, "CHANGECODE_DESC": "Merger", "CERT": 99, "ACQ_CERT": 3, "SUR_CERT": 3}
    save("events_2023q1.json", [event | {"OUT_CERT": 2}, event | {"CHANGECODE": 820, "OUT_CERT": 1}])
    pd.DataFrame({"CERT": [1, 2, 3, 4], "DEPDOM": 100}).to_csv(
        tmp_path / "data/clean/banks_2022.csv", index=False)
    pd.DataFrame({"CERT": [1, 2, 3, 4], "score": 1.0}).to_csv(
        tmp_path / "outputs/scores_2022.csv", index=False)

    monkeypatch.chdir(tmp_path)  # the SQL reads paths relative to the current folder
    con = duckdb.connect()
    run_sql(con, "03_outcomes.sql")
    rows = con.sql("SELECT CERT, status, deposit_change_pct FROM outcomes").fetchall()
    assert rows == [(1, "main", -10.0), (2, "failed", None), (3, "deal", 50.0),
                    (4, "no March report", None)]


def test_saved_scores_come_only_from_the_frozen_2022_file():
    banks = pd.read_csv(CLEAN / "banks_2022.csv")
    saved = pd.read_csv(OUT / "scores_2022.csv")
    assert (fragility_score(banks[SCORE_FIELDS]) == saved.score).all()
    assert not any("23" in column for column in banks.columns)
