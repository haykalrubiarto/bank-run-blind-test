"""Stage 1: check the end-2022 bank reports. Uses no 2023 deposit data.

Writes outputs/data_check.json, outputs/three_bank_check.csv
and outputs/uninsured_not_reported.csv.
Run: uv run src/data_check.py
"""
import json
import re
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs"

ONE_BILLION = 1_000_000  # both sources report thousands of dollars
STRESS_BEGAN = pd.Timestamp("2023-03-08")  # SVB announced its losses that day
THREE_BANKS = [24735, 57053, 59017]  # SVB, Signature, First Republic

# Our field name -> FFIEC schedule and line-item code
FFIEC_ITEMS = {
    "ASSET": ("RC", "2170"),
    "DEPDOM": ("RC", "2200"),
    "EQ": ("RC", "3210"),
    "SCHA": ("RCB", "1754"),
    "SCHF": ("RCB", "1771"),
    "DEPUNA": ("RCO", "5597"),
}


def load_fdic():
    reply = json.loads((RAW / "fdic_20221231.json").read_text())
    return pd.DataFrame(r["data"] for r in reply["data"]), reply["meta"]["index"]["name"]


def load_ffiec(items=FFIEC_ITEMS):
    """One row per bank. A blank in the report stays blank (NaN), unlike in the FDIC API."""
    with zipfile.ZipFile(RAW / "ffiec_20221231.zip") as z:
        def schedule(pattern):
            parts = [pd.read_csv(z.open(n), sep="\t", dtype=str).set_index("IDRSSD")
                     for n in sorted(z.namelist()) if re.search(pattern, n)]
            return pd.concat(parts, axis=1)

        info = schedule("Bulk POR")
        sheets = {s: schedule(f"Schedule {s} 12312022") for s in ("RC", "RCB", "RCO")}
        as_of = re.search(r"as of (\S+)", z.read("Readme.txt").decode())[1]

    out = pd.DataFrame({"last_updated": pd.to_datetime(info["Last Date/Time Submission Updated On"])})
    for field, (sheet, code) in items.items():
        # RCFD = whole bank including foreign offices; RCON = domestic. Prefer RCFD.
        versions = [pd.to_numeric(sheets[sheet][p + code].reindex(out.index), errors="coerce")
                    for p in ("RCFD", "RCON") if p + code in sheets[sheet]]
        out[field] = versions[0] if len(versions) == 1 else versions[0].combine_first(versions[1])
    out.index = out.index.astype(int)
    return out, as_of


def check(fdic, ffiec):
    """Return the counts for the report and the FDIC-insured $1bn+ banks matched to FFIEC."""
    large = fdic[fdic.ASSET >= ONE_BILLION]
    insured = large[large.INSFDIC == 1]
    both = insured.merge(ffiec, left_on="RSSDID", right_index=True, suffixes=("", "_ffiec"))

    zero = both.DEPUNA == 0
    blank = both.DEPUNA_ffiec.isna()
    # A zero is believable only when insured deposits already cover all domestic deposits.
    unexplained = zero & (both.DEPINS < both.DEPDOM)
    usable = both[~unexplained & (both.EQ > 0)]
    late = usable.last_updated >= STRESS_BEGAN

    counts = {
        "institutions_all_sizes": len(fdic),
        "institutions_1bn_plus": len(large),
        "not_fdic_insured_1bn_plus": len(large) - len(insured),
        "insured_1bn_plus": len(insured),
        "duplicate_cert": int(fdic.CERT.duplicated().sum()),
        "missing_by_field_insured_1bn_plus": {f: int(insured[f].isna().sum()) for f in FFIEC_ITEMS},
        "zero_by_field_insured_1bn_plus": {f: int((insured[f] == 0).sum()) for f in FFIEC_ITEMS},
        "insured_foreign_branches_no_equity": len(insured) - len(both),
        "matched_to_ffiec": len(both),
        "values_differing_from_ffiec": {
            f: int((both[f] != both[f + "_ffiec"].fillna(0)).sum()) for f in FFIEC_ITEMS},
        "uninsured_zero_but_blank_in_ffiec": int((zero & blank).sum()),
        "uninsured_zero_reported_but_contradicted": both[unexplained & ~blank].NAME.tolist(),
        "uninsured_zero_genuine": both[zero & ~unexplained].NAME.tolist(),
        "uninsured_treated_as_missing": int(unexplained.sum()),
        "uninsured_treated_as_missing_below_1_5bn": int((both[unexplained].ASSET < 1_500_000).sum()),
        "zero_or_negative_equity": both[both.EQ <= 0].NAME.tolist(),
        "uninsured_above_domestic_deposits": both[both.DEPUNA > both.DEPDOM].NAME.tolist(),
        "usable_for_score": len(usable),
        "usable_no_held_to_maturity": int((usable.SCHA == 0).sum()),
        "usable_updated_on_or_after_2023_03_08": int(late.sum()),
        "usable_updated_before_2023_03_08": int((~late).sum()),
    }
    return counts, both.assign(uninsured_missing=unexplained)


def main():
    fdic, fdic_version = load_fdic()
    ffiec, ffiec_as_of = load_ffiec()
    counts, both = check(fdic, ffiec)
    counts = {"fdic_index": fdic_version, "ffiec_as_of": ffiec_as_of, **counts}

    OUT.mkdir(exist_ok=True)
    (OUT / "data_check.json").write_text(json.dumps(counts, indent=2) + "\n")
    three = both[both.CERT.isin(THREE_BANKS)]
    columns = ["CERT", "NAME", "last_updated"] + [c for f in FFIEC_ITEMS for c in (f, f + "_ffiec")]
    three[columns].to_csv(OUT / "three_bank_check.csv", index=False)
    both[both.uninsured_missing][["CERT", "NAME", "STALP", "ASSET", "DEPDOM", "DEPINS"]].to_csv(
        OUT / "uninsured_not_reported.csv", index=False)
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
