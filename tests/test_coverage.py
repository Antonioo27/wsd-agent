"""Coverage of the mapping: is every gold key among the generated candidates?

Every system picks its answer among candidates(lemma, pos). An instance whose
gold key is not a candidate cannot be solved by any system, so coverage below
100% would mean a bug in the mapping and a lower ceiling on recall.
"""

from pathlib import Path

import pytest

from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.wordnet import DEFAULT_DATA_DIR, candidates, load_wordnet

EVAL_DIR = (
    Path(__file__).resolve().parents[1]
    / "data/WSD_Evaluation_Framework/Evaluation_Datasets"
)
DATASETS = ["senseval2", "senseval3", "semeval2007", "semeval2013", "semeval2015", "ALL"]


@pytest.mark.skipif(
    not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists(),
    reason="WordNet not downloaded",
)
@pytest.mark.parametrize("name", DATASETS)
def test_every_gold_key_is_a_candidate(name):
    xml_path = EVAL_DIR / name / f"{name}.data.xml"
    gold_path = EVAL_DIR / name / f"{name}.gold.key.txt"
    if not xml_path.exists():
        pytest.skip("dataset not downloaded")
    wn = load_wordnet()
    gold = load_gold(gold_path)
    cache: dict[tuple[str, str], set[str]] = {}
    uncovered = []
    for instance in load_corpus(xml_path).instances():
        pair = (instance.lemma, instance.pos)
        if pair not in cache:
            cache[pair] = {c.key for c in candidates(wn, *pair)}
        missing = set(gold[instance.id]) - cache[pair]
        if missing:
            uncovered.append((instance.id, instance.lemma, instance.pos, sorted(missing)))
    assert uncovered == []
