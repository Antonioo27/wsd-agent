"""Scores of a system on subsets of a dataset (docs/DECISIONS.md, D-022).

Each instance gets a label (its PoS, its polysemy bin, or the route the
agent's router gave it), and every label is scored as a dataset of its own:
the gold file and the prediction file are filtered to the instances with that
label and passed to the official Scorer.java. Precision is then measured over
the answers given in the subset and recall over the subset's instances.

This reproduces the F1 per PoS of Table 4 of Raganato et al. (2017) from the
paper's own output files (tests/test_breakdown.py).
"""

import json
import tempfile
from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from nltk.corpus.reader.wordnet import WordNetCorpusReader

from wsd_agent.corpus import Instance
from wsd_agent.predictions import Score, run_scorer
from wsd_agent.stats import POLYSEMY_BINS, POS_TAGS, polysemy_bin
from wsd_agent.wordnet import candidates

POS_LABELS = POS_TAGS
POLYSEMY_LABELS = tuple(label for label, _, _ in POLYSEMY_BINS)

# Route of the router shared by agents v1 and v2 (src/wsd_agent/agent.py):
# one candidate, or the fast answer agreed with both votes, or it did not.
ROUTE_LABELS = ("monosemous", "agreement", "disagreement")
_ROUTE_TO_LABEL = {
    "monosemous": "monosemous",
    "accepted": "agreement",
    # Every route that starts after a disagreement (v1: deepen; v2: ReAct loop).
    "deepened": "disagreement",
    "fallback": "disagreement",
    "no-answer": "disagreement",
    "agent": "disagreement",
    "no-evidence": "disagreement",
}


@dataclass(frozen=True)
class GroupScore:
    instances: int  # instances of the subset in the gold file
    answered: int  # predictions given for those instances
    score: Score


def pos_labels(instances: Iterable[Instance]) -> dict[str, str]:
    """{instance_id: PoS tag}."""
    return {instance.id: instance.pos for instance in instances}


def polysemy_labels(
    instances: Iterable[Instance], wordnet: WordNetCorpusReader
) -> dict[str, str]:
    """{instance_id: polysemy bin of its number of WordNet candidates}."""
    n_candidates: dict[tuple[str, str], int] = {}
    labels = {}
    for instance in instances:
        pair = (instance.lemma, instance.pos)
        if pair not in n_candidates:
            n_candidates[pair] = len(candidates(wordnet, *pair))
        labels[instance.id] = polysemy_bin(n_candidates[pair])
    return labels


def route_labels(outcomes_path: str | Path) -> dict[str, str]:
    """{instance_id: ROUTE_LABELS entry}, read from an agent run's outcomes.jsonl."""
    labels = {}
    with open(outcomes_path, encoding="utf-8") as f:
        for line in f:
            outcome = json.loads(line)
            route = outcome["route"]
            if route not in _ROUTE_TO_LABEL:
                raise ValueError(f"{outcome['instance_id']}: unknown route {route!r}")
            labels[outcome["instance_id"]] = _ROUTE_TO_LABEL[route]
    return labels


def _lines_by_id(path: str | Path) -> dict[str, str]:
    """{instance_id: whole line}, for a gold or prediction file."""
    text = Path(path).read_text(encoding="utf-8")
    return {line.split(" ", 1)[0]: line for line in text.splitlines() if line}


def score_groups(
    gold_path: str | Path,
    predictions_path: str | Path,
    labels: Mapping[str, str],
    order: Iterable[str],
) -> dict[str, GroupScore]:
    """Score predictions_path on each label in order, with the official scorer.

    labels must give a label to every instance of the gold file, and every
    prediction must be for an instance of the gold file: otherwise a subset
    would be scored on the wrong instances without any warning.
    """
    gold = _lines_by_id(gold_path)
    predictions = _lines_by_id(predictions_path)
    if missing := gold.keys() - labels.keys():
        raise ValueError(f"{len(missing)} gold instances without a label, e.g. {min(missing)}")
    if extra := predictions.keys() - gold.keys():
        raise ValueError(f"{len(extra)} predictions not in the gold file, e.g. {min(extra)}")

    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        gold_subset, predictions_subset = Path(tmp, "gold.key"), Path(tmp, "predictions.key")
        for label in order:
            ids = [i for i in gold if labels[i] == label]
            if not ids:
                raise ValueError(f"no gold instance with label {label!r}")
            answered = [i for i in ids if i in predictions]
            gold_subset.write_text("".join(gold[i] + "\n" for i in ids), encoding="utf-8")
            predictions_subset.write_text(
                "".join(predictions[i] + "\n" for i in answered), encoding="utf-8"
            )
            score, _ = run_scorer(gold_subset, predictions_subset)
            results[label] = GroupScore(len(ids), len(answered), score)
    return results


def label_counts(labels: Mapping[str, str], order: Iterable[str]) -> dict[str, int]:
    """Number of instances of each label, in order."""
    counts = Counter(labels.values())
    return {label: counts[label] for label in order}
