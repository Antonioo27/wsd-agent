"""Run the classical baselines on every evaluation dataset.

Each run is saved in results/ (see src/wsd_agent/predictions.py). The F1 is
printed next to Raganato et al. (2017): Table 2 for the five datasets,
Table 4 for ALL. The paper has no Simplified Lesk ("-"); its extended Lesk is
shown next to both of our Extended Lesk variants, its Leskext+emb next to ours.
The paper does not report Naive Bayes.

At the end, three supervised systems of the paper (trained on SemCor) are
scored from their output files in Output_Systems_ALL/, as reference rows: the
files cover ALL, and each dataset is the subset of lines with its prefix.

The LLM runs are not run here (they need the API): the report lists the most
recent run of each LLM system and dataset found in results/, read from its
config.json (see scripts/run_llm_direct.py and scripts/run_agent.py).

Usage:
    uv run python scripts/run_baselines.py
    uv run python scripts/run_baselines.py --results-md docs/RESULTS.md
"""

import argparse
import json
import tempfile
from datetime import date
from pathlib import Path

from wsd_agent.baselines import SemCorMFS, wn_first_sense
from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.lesk import ExtendedLesk, SimplifiedLesk, gloss_idf, load_stopwords
from wsd_agent.lesk_emb import LeskEmb, TermVectors
from wsd_agent.naive_bayes import NaiveBayesWSD
from wsd_agent.predictions import RESULTS_DIR, git_state, run_scorer, save_run, write_predictions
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
NAIVE_BAYES_PARAMS = {
    "training": "SemCor, every sense key of a line",
    "features": "sentence, NOUN/VERB/ADJ/ADV lemmas, nltk stopwords removed, set",
    "smoothing": "add-one; words never seen with the lemma ignored",
    "unseen_lemma": "one candidate: that one; otherwise no answer (as mfs-semcor)",
    "ties": "earlier WordNet sense",
}

# Supervised systems of the paper trained on SemCor: output file -> F1 (Tables 2 and 4).
PAPER_SYSTEMS = {
    "IMS_semcor": {"senseval2": 70.9, "senseval3": 69.3, "semeval2007": 61.3,
                   "semeval2013": 65.3, "semeval2015": 69.5, "ALL": 68.4},
    "IMSemb-s_semcor": {"senseval2": 72.2, "senseval3": 70.4, "semeval2007": 62.6,
                        "semeval2013": 65.9, "semeval2015": 71.5, "ALL": 69.6},
    "context2vec_semcor": {"senseval2": 71.8, "senseval3": 69.1, "semeval2007": 61.3,
                           "semeval2013": 65.6, "semeval2015": 71.9, "ALL": 69.0},
}


def score_paper_systems() -> list[dict]:
    """Score the paper's output files on every dataset; print and return the rows."""
    rows = []
    print("\n| Paper system (SemCor) | Dataset | P | R | F1 | F1 paper |")
    print("|---|---|---|---|---|---|")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "p.key"
        for name, paper_f1 in PAPER_SYSTEMS.items():
            output = load_gold(FRAMEWORK / "Output_Systems_ALL" / f"{name}.key")
            for dataset in DATASETS:
                if dataset == "ALL":
                    answers = {i: keys[0] for i, keys in output.items()}
                else:
                    prefix = f"{dataset}."
                    answers = {i[len(prefix):]: keys[0] for i, keys in output.items()
                               if i.startswith(prefix)}
                write_predictions(answers, path)
                gold = FRAMEWORK / "Evaluation_Datasets" / dataset / f"{dataset}.gold.key.txt"
                s = run_scorer(gold, path)[0]
                print(f"| {name} | {dataset} | {s.precision} | {s.recall} | {s.f1} "
                      f"| {paper_f1[dataset]} |")
                rows.append({"system": name, "dataset": dataset, "score": s,
                             "paper_f1": paper_f1[dataset]})
    return rows


# Names used in docs/RESULTS.md.
DISPLAY_NAMES = {
    "wn-first-sense": "Primo senso di WordNet",
    "mfs-semcor": "MFS su SemCor",
    "simplified-lesk": "Simplified Lesk",
    "extended-lesk": "Extended Lesk (conteggio)",
    "extended-lesk-idf": "Extended Lesk (idf)",
    "leskext-emb": "Lesk esteso + embeddings",
    "naive-bayes": "Naive Bayes su SemCor",
    "IMS_semcor": "IMS",
    "IMSemb-s_semcor": "IMS-s+emb",
    "context2vec_semcor": "Context2Vec",
}


# LLM systems reported from their latest run in results/ (scripts/run_llm_direct.py,
# scripts/run_agent.py).
LLM_SYSTEMS = {
    "llm-direct-minimal": "Gemma 4 26B, prompt diretto, ragionamento spento",
    "llm-direct-high": "Gemma 4 26B, prompt diretto, ragionamento acceso",
    "agent-v1-deep-minimal": "Agente ibrido v1, approfondimento con ragionamento spento",
    "agent-v1-deep-high": "Agente ibrido v1, approfondimento con ragionamento acceso",
    "agent-v2-react-high": "Agente ibrido v2, approfondimento ReAct con ragionamento acceso",
}


def latest_llm_runs(results_dir: Path = RESULTS_DIR) -> list[dict]:
    """config.json of the most recent run of each (LLM system, dataset), in LLM_SYSTEMS order."""
    latest = {}
    # Folder names start with the date and time, so sorting them sorts the runs.
    for run_dir in sorted(results_dir.glob("*_*-*_*")):
        config = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
        if config["system"] in LLM_SYSTEMS:
            latest[config["system"], config["dataset"]] = {**config, "run_dir": run_dir}
    order = {name: i for i, name in enumerate(LLM_SYSTEMS)}
    return sorted(latest.values(),
                  key=lambda c: (order[c["system"]], DATASETS.index(c["dataset"])))


def _llm_table(runs: list[dict]) -> list[str]:
    if not runs:
        return ["Nessun run LLM in `results/`."]
    lines = ["| Sistema | Dataset | Risposte | P | R | F1 | Commit del run | Cartella in `results/` |",
             "|---|---|---|---|---|---|---|---|"]
    for c in runs:
        s, v = c["score"], c["versions"]
        commit = v["git_commit"][:7] + (" (modifiche non committate)" if v["git_dirty"] else "")
        lines.append(f"| {LLM_SYSTEMS[c['system']]} | {c['dataset']} | {c['answered_instances']:,} "
                     f"| {s['precision']} | {s['recall']} | {s['f1']} | `{commit}` "
                     f"| `{c['run_dir'].name}` |")
    return lines


def _f1_table(rows: list[dict], with_paper: bool) -> list[str]:
    header = ["Sistema"] + [d + (" (dev)" if d == "semeval2007" else "") for d in DATASETS]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    systems = list(dict.fromkeys(r["system"] for r in rows))
    for system in systems:
        cells = [DISPLAY_NAMES[system]]
        for dataset in DATASETS:
            r = next(r for r in rows if r["system"] == system and r["dataset"] == dataset)
            cell = f"{r['score'].f1}"
            if with_paper and r["paper_f1"] is not None:
                cell += f" ({r['paper_f1']})"
            cells.append(cell)
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def write_results_md(
    path: Path, rows: list[dict], paper_rows: list[dict], llm_runs: list[dict]
) -> None:
    git = git_state()
    status = ("**attenzione: c'erano modifiche non committate, questi run non sono citabili**"
              if git["git_dirty"] else "nessuna modifica non committata")
    lines = [
        "# Risultati delle baseline",
        "",
        "Documento generato da `uv run python scripts/run_baselines.py --results-md docs/RESULTS.md`:",
        "non modificarlo a mano, rilancia lo script.",
        "",
        f"- Data: {date.today().isoformat()}",
        f"- Commit: `{git['git_commit']}` ({status})",
        "- Punteggi calcolati con lo scorer ufficiale `Scorer.java`; ogni run è in `results/` (cartelle elencate in fondo).",
        "- Fra parentesi la F1 riportata da Raganato et al. (2017), Tabelle 2 e 4, dove esiste.",
        "",
        "## F1 per dataset",
        "",
        *_f1_table(rows, with_paper=True),
        "",
        "## Su ALL",
        "",
        "| Sistema | Risposte | P | R | F1 | F1 paper |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        if r["dataset"] == "ALL":
            s = r["score"]
            paper = r["paper_f1"] if r["paper_f1"] is not None else "-"
            lines.append(f"| {DISPLAY_NAMES[r['system']]} | {r['answered']:,} | {s.precision} "
                         f"| {s.recall} | {s.f1} | {paper} |")
    lines += [
        "",
        "## Sistemi supervisionati del paper (riferimento)",
        "",
        "Addestrati su SemCor; valutati con il nostro scorer dai file di `Output_Systems_ALL/`",
        "(per ogni dataset, le righe con il suo prefisso). Fra parentesi la F1 del paper.",
        "",
        *_f1_table(paper_rows, with_paper=True),
        "",
        "## LLM",
        "",
        "Non rieseguiti da questo script (richiedono l'API): per ogni sistema e dataset, il run più",
        "recente in `results/`, letto dal suo `config.json`. Si rilanciano con",
        "`uv run --env-file .env python scripts/run_llm_direct.py --thinking MINIMAL|HIGH` e",
        "`uv run --env-file .env python scripts/run_agent.py --version 1|2 --deep-thinking MINIMAL|HIGH`",
        "(le risposte già ottenute vengono dalla cache `cache/llm.jsonl`).",
        "",
        *_llm_table(llm_runs),
        "",
        "## Run",
        "",
        "| Sistema | Dataset | Cartella in `results/` |",
        "|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| {r['system']} | {r['dataset']} | `{r['run_dir'].name}` |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--results-md", type=Path, metavar="PATH",
                        help="also write the results tables to PATH (e.g. docs/RESULTS.md)")
    args = parser.parse_args()

    wordnet = load_wordnet()
    semcor = FRAMEWORK / "Training_Corpora/SemCor"
    semcor_corpus = load_corpus(semcor / "semcor.data.xml")
    semcor_gold = load_gold(semcor / "semcor.gold.key.txt")
    mfs = SemCorMFS(semcor_corpus, semcor_gold)
    stopwords = load_stopwords()
    naive_bayes = NaiveBayesWSD(semcor_corpus, semcor_gold, wordnet, stopwords)
    lesk = SimplifiedLesk(wordnet, stopwords)
    extended = ExtendedLesk(wordnet, stopwords)
    extended_idf = ExtendedLesk(wordnet, stopwords, gloss_idf(wordnet, stopwords))
    lesk_emb = LeskEmb(wordnet, TermVectors.load())

    rows = []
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
            "naive-bayes": (naive_bayes.predict(instances), NAIVE_BAYES_PARAMS),
        }
        for system, (predictions, params) in systems.items():
            result = save_run(system, dataset, predictions, gold, params=params)
            s = result.score
            paper_f1 = PAPER_F1.get(system, {}).get(dataset)
            print(f"| {system} | {dataset} | {s.precision} | {s.recall} | {s.f1} "
                  f"| {paper_f1 if paper_f1 is not None else '-'} |")
            rows.append({"system": system, "dataset": dataset, "score": s,
                         "paper_f1": paper_f1, "answered": len(predictions),
                         "run_dir": result.run_dir})
    paper_rows = score_paper_systems()
    if args.results_md:
        write_results_md(args.results_md, rows, paper_rows, latest_llm_runs())
        print(f"\nWritten {args.results_md}")


if __name__ == "__main__":
    main()
