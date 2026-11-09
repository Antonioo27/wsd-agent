"""Paired comparison of two WSD systems on the same instances (docs/DECISIONS.md, D-026).

Exact McNemar test. Only the discordant instances count: those that one system
gets right and the other gets wrong. If the two systems are equally good, each
discordant instance goes to either one with probability 1/2, so the number won
only by A follows a Binomial(n, 1/2), with n = only_a + only_b. The two-sided
p-value is the probability of a split at least as uneven as the observed one:

    p = min(1, 2 * sum_{j=0}^{min(only_a, only_b)} C(n, j) / 2^n)

An instance is right when the predicted key is one of its gold keys, the rule
of the official Scorer.java for one key per line; an instance without an
answer is wrong.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from math import comb

from wsd_agent.gold import GoldKeys


@dataclass(frozen=True)
class Comparison:
    instances: int
    correct_a: int
    correct_b: int
    only_a: int  # right for A, wrong for B
    only_b: int  # right for B, wrong for A
    p_value: float


def correct_ids(gold: GoldKeys, predictions: GoldKeys) -> set[str]:
    """Ids of the instances whose predicted key is one of the gold keys.

    predictions has the format of the gold file, read with load_gold. A
    prediction for an instance that is not in the gold file, or with more than
    one key, is rejected: it would mean the wrong gold file or a wrong format.
    """
    correct = set()
    for instance_id, keys in predictions.items():
        if instance_id not in gold:
            raise ValueError(f"prediction for {instance_id!r}, which is not in the gold file")
        if len(keys) != 1:
            raise ValueError(f"{instance_id!r}: {len(keys)} predicted keys instead of 1")
        if keys[0] in gold[instance_id]:
            correct.add(instance_id)
    return correct


def mcnemar_exact(only_a: int, only_b: int) -> float:
    """Two-sided p-value of the exact McNemar test (binomial test with p = 1/2)."""
    if only_a < 0 or only_b < 0:
        raise ValueError("counts must be non-negative")
    n = only_a + only_b
    if n == 0:
        return 1.0
    tail = sum(comb(n, j) for j in range(min(only_a, only_b) + 1))
    # Integer division of exact integers, rounded once to a float.
    return min(1.0, 2 * tail / 2**n)


def compare(
    gold: GoldKeys,
    predictions_a: GoldKeys,
    predictions_b: GoldKeys,
    ids: Iterable[str] | None = None,
) -> Comparison:
    """McNemar comparison of two prediction sets on ids (all gold instances if None)."""
    selected = set(gold) if ids is None else set(ids)
    if not selected <= gold.keys():
        raise ValueError("some ids are not in the gold file")
    right_a = correct_ids(gold, predictions_a) & selected
    right_b = correct_ids(gold, predictions_b) & selected
    only_a, only_b = len(right_a - right_b), len(right_b - right_a)
    return Comparison(
        instances=len(selected),
        correct_a=len(right_a),
        correct_b=len(right_b),
        only_a=only_a,
        only_b=only_b,
        p_value=mcnemar_exact(only_a, only_b),
    )


def bonferroni(p_values: Sequence[float]) -> list[float]:
    """Bonferroni correction for a family of m tests: each p times m, at most 1."""
    m = len(p_values)
    return [min(1.0, p * m) for p in p_values]
