"""Run the classical baselines on every evaluation dataset.

Each run is saved in results/ (see src/wsd_agent/predictions.py). The F1 is
printed next to Raganato et al. (2017): Table 2 for the five datasets,
Table 4 for ALL. The paper has no Simplified Lesk ("-").

Usage:
    uv run python scripts/run_baselines.py
"""

from pathlib import Path

from wsd_agent.baselines import SemCorMFS, wn_first_sense
from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.lesk import SimplifiedLesk, load_stopwords
from wsd_agent.predictions import save_run
from wsd_agent.wordnet import load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"
DATASETS = ["senseval2", "senseval3", "semeval2007", "semeval2013", "semeval2015", "ALL"]

# F1 reported in the paper (Table 2 and Table 4).
PAPER_F1 = {
    "wn-first-sense": {"senseval2": 66.8, "senseval3": 66.2, "semeval2007": 55.2,
                       "semeval2013": 63.0, "semeval2015": 67.8, "ALL": 65.2},
    "mfs-semcor": {"senseval2": 65.6, "senseval3": 66.0, "semeval2007": 54.5,
                   "semeval2013": 63.8, "semeval2015": 67.1, "ALL": 64.8},
}

LESK_PARAMS = {
    "context": "sentence, NOUN/VERB/ADJ/ADV lemmas",
    "stopwords": "nltk english (198)",
    "signature": "definition + examples, all WordNet base forms",
    "overlap": "distinct words",
    "ties_and_zero": "earlier WordNet sense",
}


def main() -> None:
    wordnet = load_wordnet()
    semcor = FRAMEWORK / "Training_Corpora/SemCor"
    mfs = SemCorMFS(load_corpus(semcor / "semcor.data.xml"),
                    load_gold(semcor / "semcor.gold.key.txt"))
    lesk = SimplifiedLesk(wordnet, load_stopwords())

    print("| System | Dataset | P | R | F1 | F1 paper |")
    print("|---|---|---|---|---|---|")
    for dataset in DATASETS:
        folder = FRAMEWORK / "Evaluation_Datasets" / dataset
        instances = list(load_corpus(folder / f"{dataset}.data.xml").instances())
        gold = folder / f"{dataset}.gold.key.txt"
        systems = {
            "wn-first-sense": (wn_first_sense(instances, wordnet), {}),
            "mfs-semcor": (mfs.predict(instances, wordnet), {"training": "SemCor"}),
            "simplified-lesk": (lesk.predict(instances), LESK_PARAMS),
        }
        for system, (predictions, params) in systems.items():
            s = save_run(system, dataset, predictions, gold, params=params).score
            print(f"| {system} | {dataset} | {s.precision} | {s.recall} | {s.f1} "
                  f"| {PAPER_F1.get(system, {}).get(dataset, '-')} |")


if __name__ == "__main__":
    main()
