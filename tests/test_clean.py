import json

import duckdb
import pandas as pd

from clean import CLEAN, run_sql
from data_check import OUT


def test_each_rule_removes_the_right_bank():
    good = dict(RSSDID=1, NAME="x", CITY="x", STALP="NY", INSFDIC=1, ASSET=1_000_000,
                DEPDOM=100, DEPUNA=40, DEPINS=60, SCHA=9, SCHF=8, EQ=10.0)
    cases = {
        "kept": {},
        "kept: genuine zero": {"DEPUNA": 0, "DEPINS": 100},
        "1.": {"ASSET": 999_999, "INSFDIC": 0},  # breaks two rules, counted once
        "2.": {"INSFDIC": 0},
        "3.": {"EQ": None},
        "4.": {"DEPUNA": 0},
        "5.": {"EQ": 0.0},
        "6.": {"SCHF": None},
    }
    rows = pd.DataFrame([good | change | {"CERT": i} for i, change in enumerate(cases.values())])
    con = duckdb.connect()
    con.execute("CREATE TABLE fdic AS SELECT * FROM rows")
    con.execute("CREATE TABLE ffiec AS SELECT 1 AS RSSDID, TIMESTAMP '2023-03-08' AS last_updated")
    run_sql(con, "02_clean.sql")

    removed = [r[0] for r in con.sql("SELECT removed_by FROM labelled ORDER BY CERT").fetchall()]
    assert [r[:2] if r else "kept" for r in removed] == [c[:4] if c[0] == "k" else c for c in cases]
    assert con.sql("SELECT removed FROM cleaning_log").fetchall() == [(1,)] * 6
    assert con.sql("SELECT remaining FROM cleaning_log").fetchall()[-1] == (2,)
    assert con.sql("SELECT DISTINCT updated_before_stress FROM banks").fetchall() == [(False,)]


def test_saved_files_agree_with_the_stage_1_count():
    """Stage 1 counted usable banks in pandas; the SQL must reach the same answer."""
    counts = json.loads((OUT / "data_check.json").read_text())
    banks = pd.read_csv(CLEAN / "banks_2022.csv")
    assert set(counts["values_differing_from_ffiec"].values()) == {0}
    assert len(banks) == counts["usable_for_score"]
    assert banks.updated_before_stress.sum() == counts["usable_updated_before_2023_03_08"]
    assert banks.CERT.is_unique and banks.notna().all().all()
