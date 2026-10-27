"""Run the classical baselines on every evaluation dataset.

Each run is saved in results/ (see src/wsd_agent/predictions.py). The F1 is
printed next to Raganato et al. (2017): Table 2 for the five datasets,
Table 4 for ALL. The paper has no Simplified Lesk ("-"); its extended Lesk is
shown next to both of our Extended Lesk variants, its Leskext+emb next to ours.

Usage:
    uv run python scripts/run_baselines.py
"""

from pathlib import Path

from wsd_agent.baselines import SemCorMFS, wn_first_sense
from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.lesk import ExtendedLesk, SimplifiedLesk, gloss_idf, load_stopwords
from wsd_agent.lesk_emb import LeskEmb, TermVectors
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
# The paper's extended Lesk (with tf-idf weights) is shown next to both of our variants.
PAPER_F1["extended-lesk"] = PAPER_F1["extended-lesk-idf"] = {
    "senseval2": 50.6, "senseval3": 44.5, "semeval2007": 32.0,
    "semeval2013": 53.6, "semeval2015": 51.0, "ALL": 48.7,
}
PAPER_F1["leskext-emb"] = {"senseval2": 63.0, "senseval3": 63.7, "semeval2007": 56.7,
                           "semeval2013": 66.2, "semeval2015": 64.6, "ALL": 63.7}
LESK_EMB_PARAMS = {
    "method": "Basile et al. 2014 (Raganato et al. 2017: Leskext+emb), on WordNet glosses",
    "vectors": "termvectors_en.bin (pippokill/lesk-wsd-dsm), 400 dims",
    "context": "content words of the whole document, word forms",
    "gloss": "definition (weight 2) + related synsets except antonyms (weight 1), IGF",
    "score": "0.5 cosine + 0.5 p(s|w) with add-one smoothing on WordNet counts",
}

LESK_PARAMS = {
    "context": "sentence, NOUN/VERB/ADJ/ADV lemmas",
    "stopwords": "nltk english (198)",
    "signature": "definition + examples, all WordNet base forms",
    "overlap": "distinct words",
    "ties_and_zero": "earlier WordNet sense",
}
EXTENDED_LESK_PARAMS = {
    **LESK_PARAMS,
    "signature": "definition + examples of the sense, its hypernyms and hyponyms",
    "ties_and_zero": "ties: earlier WordNet sense; no overlap: no answer (unless one candidate)",
}


def main() -> None:
    wordnet = load_wordnet()
    semcor = FRAMEWORK / "Training_Corpora/SemCor"
    mfs = SemCorMFS(load_corpus(semcor / "semcor.data.xml"),
                    load_gold(semcor / "semcor.gold.key.txt"))
    stopwords = load_stopwords()
    lesk = SimplifiedLesk(wordnet, stopwords)
    extended = ExtendedLesk(wordnet, stopwords)
    extended_idf = ExtendedLesk(wordnet, stopwords, gloss_idf(wordnet, stopwords))
    lesk_emb = LeskEmb(wordnet, TermVectors.load())

    print("| System | Dataset | P | R | F1 | F1 paper |")
    print("|---|---|---|---|---|---|")
    for dataset in DATASETS:
        folder = FRAMEWORK / "Evaluation_Datasets" / dataset
        corpus = load_corpus(folder / f"{dataset}.data.xml")
        instances = list(corpus.instances())
        gold = folder / f"{dataset}.gold.key.txt"
        systems = {
            "wn-first-sense": (wn_first_sense(instances, wordnet), {}),
            "mfs-semcor": (mfs.predict(instances, wordnet), {"training": "SemCor"}),
            "simplified-lesk": (lesk.predict(instances), LESK_PARAMS),
            "extended-lesk": (extended.predict(instances),
                              {**EXTENDED_LESK_PARAMS, "weights": "count"}),
            "extended-lesk-idf": (extended_idf.predict(instances),
                                  {**EXTENDED_LESK_PARAMS, "weights": "idf over WordNet glosses"}),
            "leskext-emb": (lesk_emb.predict(corpus), LESK_EMB_PARAMS),
        }
        for system, (predictions, params) in systems.items():
            s = save_run(system, dataset, predictions, gold, params=params).score
            print(f"| {system} | {dataset} | {s.precision} | {s.recall} | {s.f1} "
                  f"| {PAPER_F1.get(system, {}).get(dataset, '-')} |")


if __name__ == "__main__":
    main()
