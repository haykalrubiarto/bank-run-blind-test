"""Every number quoted as a result in the README must match the files in outputs/."""
import json
import re

import pandas as pd

from data_check import OUT, ROOT


def test_readme_numbers_match_outputs():
    text = (ROOT / "README.md").read_text()
    facts = json.loads((OUT / "exploratory.json").read_text())
    check = json.loads((OUT / "data_check.json").read_text())
    left_out = pd.read_csv(OUT / "left_out_of_main.csv")
    main_banks = pd.read_csv(OUT / "outcomes.csv").query("status in ['main', 'failed']")
    capture = pd.read_csv(OUT / "results.csv").query("test == 'capture'").set_index(["sample", "ranking"])
    gap = pd.read_csv(OUT / "differences.csv").query("test == 'capture'").set_index(["sample", "comparison"])
    models = pd.read_csv(OUT / "benchmark.csv").set_index("ranking").capture
    chance = json.loads((OUT / "random_guessing.json").read_text())
    no_loss = main_banks.SCHA <= main_banks.SCHF
    ten_percent = facts["ten_percent_is"]
    early = "filings updated before 8 March 2023"
    versus_u = gap.loc[("main result", "score minus U alone")]
    versus_size = gap.loc[(early, "score minus size alone")]
    missed = pd.read_csv(OUT / "hits_and_misses.csv").query("run_like and not flagged").CERT

    def table_row(label, ranking):
        r = capture.loc[("main result", ranking)]
        return f"| {label} | {r.estimate:.1%} | {r.low:.1%} to {r.high:.1%} |"

    expected = [
        f"caught {facts['caught']} of the {ten_percent} worst",
        f"Guessing would catch about {ten_percent / 10:.0f}",
        table_row("**Score**", "score"),
        table_row("Uninsured deposits alone", "U alone"),
        table_row("Bank size alone", "size alone"),
        f"| Random order | {chance['average']:.1%} | {chance['low']:.1%} to {chance['high']:.1%} |",
        f"| Logistic regression, trained on 2023 outcomes | {models['logistic regression']:.1%} |",
        f"| Random forest, trained on 2023 outcomes | {models['random forest']:.1%} |",
        f"from {100 * versus_u.low:.1f} to {100 * versus_u.high:+.1f} points",
        f"Of {check['insured_1bn_plus']} banks, {check['usable_for_score']} have the data needed",
        f"L reaches {((main_banks.SCHA - main_banks.SCHF) / main_banks.EQ).max():.0%} of equity",
        f"{check['uninsured_zero_but_blank_in_ffiec']} of the "
        f"{check['zero_by_field_insured_1bn_plus']['DEPUNA']} zeros were blanks",
        f"{check['uninsured_treated_as_missing']} banks are left out",
        f"Leave out {(left_out.status == 'deal').sum()} banks in mergers",
        f"gives {capture.loc[('with merger and acquisition banks', 'score')].estimate:.1%}",
        f"{no_loss.sum()} of the {facts['banks']} banks had no unrealised losses",
        f"{main_banks[no_loss].CERT.isin(missed).sum()} of the {facts['missed']} misses",
        f"On the {capture.loc[(early, 'score')].banks:.0f} banks",
        f"the score found {capture.loc[(early, 'score')].estimate:.1%} and its interval starts at "
        f"{capture.loc[(early, 'score')].low:.1%}",
        f"Size alone found {capture.loc[(early, 'size alone')].estimate:.1%} there",
        f"({100 * versus_size.low:.1f} to {100 * versus_size.high:+.1f} points)",
        f"lost only {-facts['smallest_loss_in_worst_10pct']:.1f}%",
    ]
    assert [e for e in expected if e not in text] == []

    # Any percentage not covered above must be one of the test's fixed settings.
    covered = " ".join(expected)
    extra = {p for p in re.findall(r"\d[\d.]*%", text) if p not in covered}
    assert extra <= {"10%", "95%"}
