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
    main = capture.loc[("main result", "score")]
    early = capture.loc[("filings updated before 8 March 2023", "score")]
    early_size = capture.loc[("filings updated before 8 March 2023", "size alone")]
    early_gap = gap.loc[("filings updated before 8 March 2023", "score minus size alone")]
    versus_u = gap.loc[("main result", "score minus U alone")]

    expected = [
        f"caught {facts['caught']} of the {facts['ten_percent_is']} worst",
        f"found {main.estimate:.1%} of the worst outflows (95% interval {main.low:.1%} to {main.high:.1%})",
        f"alone found {capture.loc[('main result', 'U alone')].estimate:.1%}",
        f"from {100 * versus_u.low:.1f} to {100 * versus_u.high:+.1f} points",
        f"by assets also caught {capture.loc[('main result', 'size alone')].estimate * facts['ten_percent_is']:.0f} of the {facts['ten_percent_is']}",
        f"found {models['logistic regression']:.1%} and {models['random forest']:.1%}",
        f"on the {early.banks:.0f} banks",
        f"interval starts at {early.low:.1%}",
        f"size alone found {early_size.estimate:.1%} there, against {early.estimate:.1%} for the score",
        f"from {100 * early_gap.low:.1f} to {100 * early_gap.high:+.1f} points",
        f"missed {facts['missed']} of the {facts['ten_percent_is']}",
        f"{check['usable_for_score']} banks have the data needed",
        f"among {facts['banks']} banks",
        f"The {(left_out.status == 'deal').sum()} banks in mergers",
        f"lost only {-facts['smallest_loss_in_worst_10pct']:.1f}%",
        f"{(main_banks.SCHA <= main_banks.SCHF).sum()} of the {facts['banks']} banks had no hidden losses",
        f"the {facts['banks_without_htm_bonds']} banks with no held-to-maturity bonds",
    ]
    assert [e for e in expected if e not in text] == []

    # Any percentage not covered above must be one of the test's fixed settings.
    covered = " ".join(expected)
    extra = {p for p in re.findall(r"\d[\d.]*%", text) if p not in covered}
    assert extra <= {"10%"}
