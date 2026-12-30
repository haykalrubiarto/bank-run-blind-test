import pandas as pd
import pytest

from stress_test import stress


def test_hidden_loss_comes_off_equity_and_assets():
    bank = stress(pd.DataFrame({"ASSET": [1000], "EQ": [100], "SCHA": [300], "SCHF": [240]})).iloc[0]
    assert bank.adjusted_equity == 40
    assert bank.equity_pct == 10
    assert bank.adjusted_equity_pct == pytest.approx(100 * 40 / 940)
