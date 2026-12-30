import numpy as np
import pandas as pd

from data_check import OUT
from evaluate import (capture, deposit_loss, hidden_loss_share, positions, spearman, top_tenth,
                      uninsured_share)


def test_ten_percent_rounds_up():
    assert top_tenth(np.arange(867)).sum() == 87
    assert top_tenth(np.arange(20)).sum() == 2


def test_capture_perfect_half_and_none():
    loss = np.arange(20)  # banks 0 and 1 lost the most
    assert capture(np.arange(20), loss) == 1
    assert capture(np.array([0, 5, 1] + [2, 3, 4] + list(range(6, 20))), loss) == 0.5
    assert capture(np.arange(20)[::-1], loss) == 0


def test_ties_use_the_tiebreak_then_the_lower_cert():
    place = positions([5, 5, 5, 9], [0.1, 0.8, 0.1, 0], np.array([30, 20, 10, 40]))
    assert place.tolist() == [3, 1, 2, 0]


def test_failed_banks_are_tied_worst_without_an_invented_number():
    banks = pd.DataFrame({"status": ["main", "failed", "failed", "main"],
                          "deposit_change_pct": [-76.0, np.nan, np.nan, 5.0]})
    loss = deposit_loss(banks)
    assert loss.tolist() == [76.0, np.inf, np.inf, -5.0]
    assert spearman(np.array([2, 3.5, 3.5, 1]), loss.to_numpy()) == 1


def test_shared_u_and_l_match_the_frozen_score():
    banks = pd.read_csv(OUT / "outcomes.csv")  # all 903, because ranks are never recalculated
    assert ((uninsured_share(banks).rank() + hidden_loss_share(banks).rank()) / 2 == banks.score).all()
