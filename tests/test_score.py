import pandas as pd
import pytest

from score import fragility_score


def four_banks():
    #      U    L     rank of U  rank of L  score
    # A   0.9  1.0        4         4        4.00
    # B   0.5  0.0        3         1.5      2.25   (B and C tie on L)
    # C   0.2  0.0        1         1.5      1.25
    # D   0.4  0.1        2         3        2.50
    return pd.DataFrame(
        {"DEPUNA": [90, 50, 20, 40], "DEPDOM": [100] * 4,
         "SCHA": [50, 0, 7, 20], "SCHF": [30, 0, 7, 15], "EQ": [20, 10, 10, 50]},
        index=["A", "B", "C", "D"],
    )


def test_matches_the_hand_worked_example():
    assert fragility_score(four_banks()).to_dict() == {"A": 4.0, "B": 2.25, "C": 1.25, "D": 2.5}


def test_row_order_does_not_matter():
    shuffled = four_banks().loc[["D", "B", "A", "C"]]
    assert fragility_score(shuffled).to_dict() == fragility_score(four_banks()).to_dict()


def test_same_bond_loss_hurts_more_with_less_equity():
    banks = pd.DataFrame({"DEPUNA": [50, 50], "DEPDOM": [100, 100],
                          "SCHA": [20, 20], "SCHF": [10, 10], "EQ": [100, 20]},
                         index=["strong", "thin"])
    score = fragility_score(banks)
    assert score["thin"] > score["strong"]


def test_input_is_not_changed():
    banks = four_banks()
    fragility_score(banks)
    pd.testing.assert_frame_equal(banks, four_banks())


@pytest.mark.parametrize("change", [
    {"DEPDOM_2023": 80},  # any extra column, such as 2023 deposits
    {"DEPUNA": None},
    {"EQ": 0},
    {"EQ": -5},
    {"DEPDOM": 0},
])
def test_bad_inputs_are_refused(change):
    with pytest.raises(ValueError):
        fragility_score(four_banks().assign(**change))
