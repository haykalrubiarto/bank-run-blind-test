"""Stage 4: add the March 2023 outcome to each scored bank.

Writes outputs/outcomes.csv and outputs/left_out_of_main.csv.
Run: uv run src/outcomes.py
"""
import duckdb

from clean import run_sql
from data_check import OUT, ROOT


def main():
    con = duckdb.connect()
    root = str(ROOT).replace("'", "''")  # the path may contain an apostrophe
    con.execute(f"SET file_search_path = '{root}'")
    run_sql(con, "03_outcomes.sql")
    con.table("outcomes").write_csv(str(OUT / "outcomes.csv"))
    con.sql("""SELECT CERT, NAME, STALP, status, deal, DEPDOM_MAR23 IS NOT NULL AS has_march_report
               FROM outcomes WHERE status <> 'main' ORDER BY status, CERT
            """).write_csv(str(OUT / "left_out_of_main.csv"))
    print(con.sql("""SELECT status, count(*) AS banks, count(DEPDOM_MAR23) AS with_march_report
                     FROM outcomes GROUP BY status ORDER BY banks DESC"""))


if __name__ == "__main__":
    main()
