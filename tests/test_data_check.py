import pandas as pd

from data_check import check


def test_blank_uninsured_is_not_a_real_zero_and_bad_equity_is_flagged():
    base = dict(ASSET=2_000_000, DEPDOM=100, DEPINS=60, SCHA=0, SCHF=0)
    fdic = pd.DataFrame([
        dict(base, CERT=1, RSSDID=1, NAME="Blank", INSFDIC=1, DEPUNA=0, EQ=10),
        dict(base, CERT=2, RSSDID=2, NAME="Genuine zero", INSFDIC=1, DEPUNA=0, EQ=10) | {"DEPINS": 100},
        dict(base, CERT=3, RSSDID=3, NAME="Negative equity", INSFDIC=1, DEPUNA=5, EQ=-1),
        dict(base, CERT=4, RSSDID=4, NAME="Not in FFIEC", INSFDIC=1, DEPUNA=5, EQ=None),
        dict(base, CERT=5, RSSDID=5, NAME="Uninsured", INSFDIC=0, DEPUNA=5, EQ=10),
        dict(base, CERT=6, RSSDID=6, NAME="Small", INSFDIC=1, DEPUNA=5, EQ=10) | {"ASSET": 999_999},
        dict(base, CERT=7, RSSDID=7, NAME="Contradicted zero", INSFDIC=1, DEPUNA=0, EQ=10),
    ])
    ffiec = fdic[fdic.CERT != 4].set_index("RSSDID").drop(columns=["CERT", "NAME", "INSFDIC", "DEPINS"])
    ffiec["DEPUNA"] = ffiec["DEPUNA"].astype(float)
    ffiec.loc[1, "DEPUNA"] = None
    ffiec["last_updated"] = pd.Timestamp("2023-03-08")

    counts, _ = check(fdic, ffiec)

    assert counts["insured_1bn_plus"] == 5
    assert counts["insured_foreign_branches_no_equity"] == 1
    assert counts["uninsured_zero_but_blank_in_ffiec"] == 1
    assert counts["uninsured_zero_genuine"] == ["Genuine zero"]
    assert counts["uninsured_zero_reported_but_contradicted"] == ["Contradicted zero"]
    assert counts["zero_or_negative_equity"] == ["Negative equity"]
    assert counts["usable_for_score"] == 1
    assert counts["usable_updated_on_or_after_2023_03_08"] == 1
    assert set(counts["values_differing_from_ffiec"].values()) == {0}
