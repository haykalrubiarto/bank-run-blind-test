"""Download the 31 December 2022 bank reports from two official sources.

1. FDIC BankFind API: the project's main data.
2. FFIEC bulk Call Report file: the second source used to check it.

The date is fixed on purpose: this script cannot fetch 2023 data.
Run: uv run src/fetch_2022.py
"""
import html
import json
import re
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, build_opener, urlopen

RAW = Path(__file__).parents[1] / "data" / "raw"

FDIC_URL = "https://api.fdic.gov/banks/financials"
FIELDS = (
    "CERT,RSSDID,NAME,CITY,STALP,REPDTE,BKCLASS,INSFDIC,CALLFORM,"
    "ASSET,DEP,DEPDOM,DEPUNA,DEPINS,SCHA,SCHF,SCHTMRES,EQ"
)

FFIEC_URL = "https://cdr.ffiec.gov/public/PWS/DownloadBulkData.aspx"
FFIEC_PREFIX = "ctl00$MainContentHolder$"


def fetch_fdic():
    query = urlencode({
        "filters": "REPDTE:20221231",
        "fields": FIELDS,
        "sort_by": "CERT",
        "sort_order": "ASC",
        "limit": 10000,  # API maximum; about 4,800 institutions report each quarter
        "format": "json",
    })
    with urlopen(f"{FDIC_URL}?{query}", timeout=120) as response:
        body = response.read()

    reply = json.loads(body)
    rows = [r["data"] for r in reply["data"]]
    if not rows or len(rows) != reply["meta"]["total"]:
        raise SystemExit(f"Incomplete download: {len(rows)} of {reply['meta']['total']} rows")
    if {r["REPDTE"] for r in rows} != {"20221231"}:
        raise SystemExit("Unexpected report date in the FDIC download")
    (RAW / "fdic_20221231.json").write_bytes(body)
    print(f"FDIC: saved {len(rows)} rows")


def fetch_ffiec():
    """The FFIEC site has no plain link, so fill in its form the way a browser does."""
    browser = build_opener(HTTPCookieProcessor(CookieJar()))

    def submit(page, **fields):
        hidden = re.findall(r'<input type="hidden" name="([^"]+)"[^>]*?value="([^"]*)"', page)
        form = {name: html.unescape(value) for name, value in hidden}
        form.update({"__EVENTTARGET": "", "__EVENTARGUMENT": ""})
        form.update({k if k.startswith("__") else FFIEC_PREFIX + k: v for k, v in fields.items()})
        return browser.open(FFIEC_URL, urlencode(form).encode(), timeout=300)

    choice = {"ListBox1": "ReportingSeriesSinglePeriod"}
    page = browser.open(FFIEC_URL, timeout=60).read().decode()
    page = submit(page, **choice, __EVENTTARGET=FFIEC_PREFIX + "ListBox1").read().decode()

    date_id = re.search(r'<option[^>]*value="(\d+)"[^>]*>\s*12/31/2022', page)
    if not date_id:
        raise SystemExit("FFIEC form changed: 12/31/2022 not offered")
    choice |= {"DatesDropDownList": date_id[1], "FormatType": "TSVRadioButton"}
    page = submit(page, **choice, __EVENTTARGET=FFIEC_PREFIX + "DatesDropDownList").read().decode()

    response = submit(page, **choice, **{"TabStrip1$Download_0": "Download"})
    if "12312022.zip" not in (response.headers.get("Content-Disposition") or ""):
        raise SystemExit("FFIEC did not return the 12/31/2022 file")
    (RAW / "ffiec_20221231.zip").write_bytes(response.read())
    print("FFIEC: saved the 12/31/2022 bulk file")


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    fetch_fdic()
    fetch_ffiec()
