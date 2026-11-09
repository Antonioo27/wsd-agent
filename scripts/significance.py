"""Exact McNemar tests between our systems, written to docs/SIGNIFICANCE.md.

See docs/DECISIONS.md, D-026. Nothing is run again: the predictions come from
the most recent run of each system in results/. Three families of tests, each
with its own Bonferroni correction:

- on ALL: agents and direct prompts (D-021);
- agent v2 against agent v1 on each dataset (D-021);
- tool ablation on senseval2: full v2 against v2 without one tool (D-025).

Before testing, the number of right answers of every run is checked against
the recall printed by the official scorer, and the ablation runs are checked
to be paired with the full v2 (same router routes, same predictions outside
the ReAct loop).

Usage:
    uv run python scripts/significance.py
    uv run python scripts/significance.py --output docs/SIGNIFICANCE.md
"""

import argparse
from datetime import date
from pathlib import Path

from wsd_agent.breakdown import route_labels
from wsd_agent.gold import load_gold
from wsd_agent.predictions import REPO_ROOT, git_state, latest_run
from wsd_agent.significance import Comparison, bonferroni, compare, correct_ids

EVAL_DIR = REPO_ROOT / "data/WSD_Evaluation_Framework/Evaluation_Datasets"
DATASETS = ["senseval2", "senseval3", "semeval2007", "semeval2013", "semeval2015"]
DATASET_NAMES = {"senseval2": "Senseval-2", "senseval3": "Senseval-3",
                 "semeval2007": "SemEval-2007 (dev)", "semeval2013": "SemEval-2013",
                 "semeval2015": "SemEval-2015", "ALL": "ALL"}

NAMES = {
    "llm-direct-minimal": "prompt diretto spento",
    "llm-direct-high": "prompt diretto acceso",
    "agent-v1-deep-high": "agente v1",
    "agent-v2-react-high": "agente v2",
}
# The comparisons of D-021 on ALL, as (A, B).
ALL_PAIRS = [
    ("agent-v2-react-high", "agent-v1-deep-high"),
    ("agent-v2-react-high", "llm-direct-high"),
    ("agent-v2-react-high", "llm-direct-minimal"),
    ("agent-v1-deep-high", "llm-direct-high"),
]
# Tools removed one at a time in the ablation of D-025, in the order of the runs.
ABLATION_DATASET = "senseval2"
ABLATED_TOOLS = ["semcor_examples", "lesk_overlap", "lesk_emb_scores", "related_senses"]
ALPHA = 0.05


def gold_path(dataset: str) -> Path:
    return EVAL_DIR / dataset / f"{dataset}.gold.key.txt"


def _num(x: float, digits: int) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


def _int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _p(p: float) -> str:
    return "< 0,0001" if p < 0.0001 else _num(p, 3)


class Runs:
    """Latest runs, loaded once and checked against the official scorer."""

    def __init__(self) -> None:
        self.used: dict[tuple[str, str], dict] = {}
        self._gold: dict[str, dict] = {}

    def gold(self, dataset: str) -> dict:
        if dataset not in self._gold:
            self._gold[dataset] = load_gold(gold_path(dataset))
        return self._gold[dataset]

    def get(self, system: str, dataset: str) -> dict:
        if (system, dataset) not in self.used:
            run = latest_run(system, dataset)
            if (REPO_ROOT / run["gold_path"]).resolve() != gold_path(dataset).resolve():
                raise RuntimeError(f"{run['run_dir'].name}: scored on {run['gold_path']}")
            gold = self.gold(dataset)
            run["predictions"] = load_gold(run["run_dir"] / "predictions.key")
            correct = len(correct_ids(gold, run["predictions"]))
            # The count must agree with the recall printed by the official scorer.
            if abs(100 * correct / len(gold) - run["score"]["recall"]) > 0.051:
                raise RuntimeError(f"{run['run_dir'].name}: {correct} right answers "
                                   f"but recall {run['score']['recall']}")
            self.used[(system, dataset)] = run
        return self.used[(system, dataset)]


def _rows(family: list[tuple[str, str, Comparison, float, float]]) -> list[str]:
    """Table of a family: (label, dataset, comparison, F1 of A, F1 of B) per test."""
    corrected = bonferroni([c.p_value for _, _, c, _, _ in family])
    m = len(family)
    lines = [
        ("| Confronto (A contro B) | Istanze | F1 A | F1 B | Giuste A | Giuste B "
         f"| Giuste solo per A | Giuste solo per B | p | p corretto (× {m}) "
         f"| Significativa a {_num(ALPHA, 2)} |"),
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for (label, _, c, f1_a, f1_b), p_corr in zip(family, corrected, strict=True):
        lines.append(
            f"| {label} | {_int(c.instances)} | {_num(f1_a, 1)} | {_num(f1_b, 1)} "
            f"| {_int(c.correct_a)} | {_int(c.correct_b)} | {_int(c.only_a)} | {_int(c.only_b)} "
            f"| {_p(c.p_value)} | {_p(p_corr)} | {'sì' if p_corr < ALPHA else 'no'} |"
        )
    return lines


def _test(runs: Runs, a: str, b: str, dataset: str, label: str):
    run_a, run_b = runs.get(a, dataset), runs.get(b, dataset)
    c = compare(runs.gold(dataset), run_a["predictions"], run_b["predictions"])
    print(f"{dataset} {a} vs {b}: {c}")
    return label, dataset, c, run_a["score"]["f1"], run_b["score"]["f1"]


def _check_paired(full: dict, ablated: dict) -> None:
    """Same routes, and the same predictions on every instance outside the loop."""
    routes = route_labels(full["run_dir"] / "outcomes.jsonl")
    if routes != route_labels(ablated["run_dir"] / "outcomes.jsonl"):
        raise RuntimeError(f"{ablated['run_dir'].name}: routes differ from the full v2")
    outside = [i for i, r in routes.items() if r != "disagreement"]
    if any(full["predictions"].get(i) != ablated["predictions"].get(i) for i in outside):
        raise RuntimeError(f"{ablated['run_dir'].name}: predictions differ outside the loop")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=Path("docs/SIGNIFICANCE.md"),
                        help="Markdown file to write (default: docs/SIGNIFICANCE.md)")
    args = parser.parse_args()
    runs = Runs()

    on_all = [_test(runs, a, b, "ALL", f"{NAMES[a]} contro {NAMES[b]}") for a, b in ALL_PAIRS]
    by_dataset = [
        _test(runs, "agent-v2-react-high", "agent-v1-deep-high", d,
              f"agente v2 contro agente v1, {DATASET_NAMES[d]}")
        for d in DATASETS
    ]
    full = "agent-v2-react-high"
    ablation = []
    for tool in ABLATED_TOOLS:
        system = f"{full}-no-{tool}"
        ablation.append(_test(runs, full, system, ABLATION_DATASET,
                              f"agente v2 contro v2 senza `{tool}`"))
        _check_paired(runs.get(full, ABLATION_DATASET), runs.get(system, ABLATION_DATASET))
    loop = sum(r == "disagreement" for r in route_labels(
        runs.get(full, ABLATION_DATASET)["run_dir"] / "outcomes.jsonl").values())

    git = git_state()
    status = ("**attenzione: c'erano modifiche non committate, questi numeri non sono citabili**"
              if git["git_dirty"] else "nessuna modifica non committata")
    lines = [
        "# Test di significatività",
        "",
        "Documento generato da `uv run python scripts/significance.py`: non modificarlo a mano,",
        "rilancia lo script. Nessun sistema viene rieseguito e nessuna richiesta va all'API.",
        "",
        f"- Data: {date.today().isoformat()}",
        f"- Commit: `{git['git_commit']}` ({status})",
        "- Test di McNemar esatto (D-026): contano solo le istanze giuste per un sistema e",
        "  sbagliate per l'altro. Se i due sistemi si equivalgono, ognuna va all'uno o all'altro",
        "  con probabilità 1/2; p è la probabilità di uno sbilanciamento almeno così grande",
        "  (bilaterale). Un'istanza senza risposta conta come sbagliata.",
        "- Il numero di risposte giuste di ogni run è verificato contro la recall dello scorer",
        "  ufficiale; le F1 sono quelle dello scorer.",
        "- Confronti multipli: correzione di Bonferroni dentro ogni famiglia (p moltiplicato per",
        "  il numero di test della famiglia, al massimo 1). È significativa una differenza con p",
        f"  corretto < {_num(ALPHA, 2)}.",
        "- Predizioni: l'ultimo run di ogni sistema in `results/` (elenco in fondo).",
        "",
        "## Su ALL (D-021)",
        "",
        *_rows(on_all),
        "",
        "## Agente v2 contro agente v1, per dataset (D-021)",
        "",
        *_rows(by_dataset),
        "",
        f"## Ablation sui tool, {DATASET_NAMES[ABLATION_DATASET]} (D-025)",
        "",
        "Agente v2 completo contro la v2 senza un tool. Verificato per ogni run: il router manda",
        f"nel ciclo ReAct le stesse {_int(loop)} istanze, e fuori dal ciclo le predizioni sono",
        "identiche; tutta la differenza viene dal ciclo.",
        "",
        *_rows(ablation),
        "",
        "## Run usati",
        "",
        "| Sistema | Dataset | Cartella in `results/` | Commit del run |",
        "|---|---|---|---|",
    ]
    for (system, dataset), run in runs.used.items():
        v = run["versions"]
        commit = v["git_commit"][:7] + (" (modifiche non committate)" if v["git_dirty"] else "")
        lines.append(f"| {system} | {dataset} | `{run['run_dir'].name}` | `{commit}` |")
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Written {args.output}")


if __name__ == "__main__":
    main()
