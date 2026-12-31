"""Stage 4: download the 31 March 2023 reports, failures and merger events.

Refuses to run unless the score is frozen and unchanged.
Run: uv run src/fetch_2023.py
"""
import json
import subprocess
from urllib.parse import urlencode
from urllib.request import urlopen

from data_check import RAW, ROOT

API = "https://api.fdic.gov/banks"
QUARTER = "[2023-01-01 TO 2023-03-31]"
FROZEN = ["src/score.py", "sql/01_load.sql", "sql/02_clean.sql",
          "data/clean/banks_2022.csv", "outputs/scores_2022.csv"]

DOWNLOADS = {
    "fdic_20230331.json": ("financials", "REPDTE:20230331",
                           "CERT,RSSDID,NAME,REPDTE,ASSET,DEP,DEPDOM,EQ"),
    "failures_2023q1.json": ("failures", f"FAILDATE:{QUARTER}", "CERT,NAME,FAILDATE"),
    "events_2023q1.json": ("history", f"EFFDATE:{QUARTER}",
                           "INSTNAME,EFFDATE,CHANGECODE,CHANGECODE_DESC,CERT,ACQ_CERT,OUT_CERT,SUR_CERT"),
}


def check_frozen():
    """Stop if the score-frozen tag is missing or a frozen file differs from it."""
    tag = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "score-frozen"],
                         cwd=ROOT, capture_output=True)
    if tag.returncode != 0:
        raise SystemExit("Stopped: the score-frozen tag is missing. Use a full git clone, "
                         "not a ZIP download or a shallow clone")
    result = subprocess.run(["git", "diff", "--quiet", "score-frozen", "--", *FROZEN], cwd=ROOT)
    if result.returncode != 0:
        raise SystemExit("Stopped: a frozen file differs from the score-frozen tag")


def main():
    check_frozen()
    for filename, (endpoint, filters, fields) in DOWNLOADS.items():
        query = urlencode({"filters": filters, "fields": fields, "limit": 10000})
        with urlopen(f"{API}/{endpoint}?{query}", timeout=120) as response:
            body = response.read()
        reply = json.loads(body)
        if not reply["data"] or len(reply["data"]) != reply["meta"]["total"]:
            raise SystemExit(f"Incomplete download: {filename}")
        (RAW / filename).write_bytes(body)
        print(f"{filename}: saved {len(reply['data'])} rows")


if __name__ == "__main__":
    main()
