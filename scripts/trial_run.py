"""Trial run: check the chain data -> candidates -> writer -> official scorer.

Two runs on ALL, both with a known expected score:
- gold-copy: the gold answers themselves, written by our writer (expected 100);
- first-candidate: the first WordNet candidate of each instance, i.e. the
  WordNet first sense (expected 65.2, Table 4 of Raganato et al. 2017).

Usage:
    uv run python scripts/trial_run.py
"""

from pathlib import Path

from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.predictions import save_run
from wsd_agent.wordnet import candidates, load_wordnet

ALL_DIR = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework/Evaluation_Datasets/ALL"
ALL_XML = ALL_DIR / "ALL.data.xml"
ALL_GOLD = ALL_DIR / "ALL.gold.key.txt"


def main() -> None:
    gold = load_gold(ALL_GOLD)
    gold_copy = {instance_id: keys[0] for instance_id, keys in gold.items()}

    wordnet = load_wordnet()
    first_candidate = {}
    for instance in load_corpus(ALL_XML).instances():
        senses = candidates(wordnet, instance.lemma, instance.pos)
        if senses:  # no candidates -> no answer (never happens on ALL)
            first_candidate[instance.id] = senses[0].key

    for system, predictions, expected in [
        ("gold-copy", gold_copy, 100.0),
        ("first-candidate", first_candidate, 65.2),
    ]:
        result = save_run(system, "ALL", predictions, ALL_GOLD)
        s = result.score
        print(f"{system:16s} P={s.precision:5.1f} R={s.recall:5.1f} F1={s.f1:5.1f} "
              f"(expected F1 {expected})  -> {result.run_dir}")


if __name__ == "__main__":
    main()
