"""Stage 2: run the SQL cleaning files through DuckDB. Uses no 2023 deposit data.

Writes data/clean/banks_2022.csv, outputs/cleaning_log.csv
and outputs/excluded_banks.csv.
Run: uv run src/clean.py
"""
import duckdb

from data_check import OUT, ROOT, load_ffiec

CLEAN = ROOT / "data" / "clean"


def run_sql(con, name):
    con.execute((ROOT / "sql" / name).read_text())


def main():
    con = duckdb.connect()
    root = str(ROOT).replace("'", "''")  # the path may contain an apostrophe
    con.execute(f"SET file_search_path = '{root}'")
    updates = load_ffiec()[0].rename_axis("RSSDID").reset_index()[["RSSDID", "last_updated"]]
    con.execute("CREATE TABLE ffiec AS SELECT * FROM updates")
    run_sql(con, "01_load.sql")

    dates = con.sql("SELECT DISTINCT REPDTE FROM fdic").fetchall()
    if dates != [("20221231",)]:
        raise SystemExit(f"Only 31 December 2022 reports are allowed, found {dates}")

    run_sql(con, "02_clean.sql")
    CLEAN.mkdir(parents=True, exist_ok=True)
    con.table("banks").write_csv(str(CLEAN / "banks_2022.csv"))
    con.table("cleaning_log").write_csv(str(OUT / "cleaning_log.csv"))
    con.table("excluded").write_csv(str(OUT / "excluded_banks.csv"))
    print(con.table("cleaning_log"))


if __name__ == "__main__":
    main()
