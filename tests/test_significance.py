"""Tests for the exact McNemar comparison of two systems."""

import pytest

from wsd_agent.significance import (
    Comparison,
    bonferroni,
    compare,
    correct_ids,
    mcnemar_exact,
)

GOLD = {
    "a": ("k1",),
    "b": ("k2", "k3"),  # two correct keys
    "c": ("k4",),
    "d": ("k5",),
}


def test_mcnemar_values_computed_by_hand():
    # n = 10, min = 0: 2 * C(10,0) / 2^10.
    assert mcnemar_exact(10, 0) == pytest.approx(2 / 1024)
    # n = 10, min = 2: 2 * (1 + 10 + 45) / 2^10.
    assert mcnemar_exact(2, 8) == pytest.approx(112 / 1024)


def test_mcnemar_is_symmetric_and_capped_at_one():
    assert mcnemar_exact(47, 29) == mcnemar_exact(29, 47)
    assert mcnemar_exact(1, 1) == 1.0  # 2 * (1 + 2) / 4 = 1.5 before the cap
    assert mcnemar_exact(0, 0) == 1.0  # no discordant instance: no evidence


def test_mcnemar_rejects_negative_counts():
    with pytest.raises(ValueError):
        mcnemar_exact(-1, 3)


def test_correct_ids_accepts_any_gold_key_and_skips_unanswered():
    predictions = {"a": ("k1",), "b": ("k3",), "c": ("k9",)}  # "d" not answered
    assert correct_ids(GOLD, predictions) == {"a", "b"}


def test_correct_ids_rejects_unknown_ids_and_several_keys():
    with pytest.raises(ValueError, match="not in the gold file"):
        correct_ids(GOLD, {"z": ("k1",)})
    with pytest.raises(ValueError, match="2 predicted keys"):
        correct_ids(GOLD, {"b": ("k2", "k3")})


def test_compare_counts_discordant_instances():
    a = {"a": ("k1",), "b": ("k2",), "c": ("k9",)}  # right on a, b
    b = {"a": ("k1",), "c": ("k4",), "d": ("k5",)}  # right on a, c, d
    assert compare(GOLD, a, b) == Comparison(
        instances=4, correct_a=2, correct_b=3, only_a=1, only_b=2,
        p_value=mcnemar_exact(1, 2),
    )
    # On a subset only its instances count.
    assert compare(GOLD, a, b, ids=["b", "c"]) == Comparison(2, 1, 1, 1, 1, 1.0)


def test_compare_rejects_ids_outside_the_gold_file():
    with pytest.raises(ValueError, match="not in the gold file"):
        compare(GOLD, {}, {}, ids=["a", "z"])


def test_bonferroni_multiplies_by_the_family_size_and_caps():
    assert bonferroni([0.01, 0.3, 0.6]) == pytest.approx([0.03, 0.9, 1.0])
    assert bonferroni([]) == []
