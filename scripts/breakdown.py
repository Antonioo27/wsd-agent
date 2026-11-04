"""F1 on ALL by PoS, polysemy and router route, and costs of the LLM systems.

See docs/DECISIONS.md, D-022 (breakdown) and D-023 (costs).

Nothing is run again: the predictions come from the most recent run on ALL of
each system in results/ (scripts/run_baselines.py, scripts/run_llm_direct.py,
scripts/run_agent.py) and, for three supervised systems of the paper, from
their output files in Output_Systems_ALL/. Every subset is scored with the
official Scorer.java (src/wsd_agent/breakdown.py).

The route of an instance is the one given by the router of agents v1 and v2
(the same for both, checked here): monosemous, agreement (fast answer = MFS
vote = Lesk+emb vote, accepted) or disagreement (sent to deepen or to the
ReAct loop). It is a property of the instance, so every system is split by it.

The costs of the LLM systems (requests and tokens) are summed from the calls
recorded in the outcomes.jsonl of their runs (src/wsd_agent/costs.py).

Usage:
    uv run python scripts/breakdown.py
    uv run python scripts/breakdown.py --output docs/BREAKDOWN.md
"""

import argparse
import json
from datetime import date
from pathlib import Path

from wsd_agent.breakdown import (
    POLYSEMY_LABELS,
    POS_LABELS,
    ROUTE_LABELS,
    label_counts,
    polysemy_labels,
    pos_labels,
    route_labels,
    score_groups,
)
from wsd_agent.corpus import load_corpus
from wsd_agent.costs import Cost, load_calls, total_cost
from wsd_agent.gold import load_gold
from wsd_agent.predictions import RESULTS_DIR, git_state, run_scorer
from wsd_agent.wordnet import load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"
ALL_DIR = FRAMEWORK / "Evaluation_Datasets/ALL"
ALL_GOLD = ALL_DIR / "ALL.gold.key.txt"

# Our systems, read from their latest run on ALL in results/.
RUN_SYSTEMS = {
    "wn-first-sense": "Primo senso di WordNet",
    "mfs-semcor": "MFS su SemCor",
    "leskext-emb": "Lesk esteso + embeddings",
    "naive-bayes": "Naive Bayes su SemCor",
    "llm-direct-minimal": "Prompt diretto, ragionamento spento",
    "llm-direct-high": "Prompt diretto, ragionamento acceso",
    "agent-v1-deep-high": "Agente v1, ragionamento acceso",
    "agent-v2-react-high": "Agente v2 ReAct, ragionamento acceso",
}
# Supervised systems of the paper (SemCor), read from Output_Systems_ALL/.
PAPER_SYSTEMS = {
    "IMS_semcor": "IMS",
    "IMSemb-s_semcor": "IMS-s+emb",
    "context2vec_semcor": "Context2Vec",
}
# Table order: classical baselines, supervised systems of the paper, LLM systems.
ORDER = ["wn-first-sense", "mfs-semcor", "leskext-emb", "naive-bayes",
         *PAPER_SYSTEMS, "llm-direct-minimal", "llm-direct-high",
         "agent-v1-deep-high", "agent-v2-react-high"]

# F1 per PoS (NOUN, VERB, ADJ, ADV) in Table 4 of Raganato et al. (2017).
PAPER_TABLE4 = {
    "wn-first-sense": (67.6, 50.3, 74.3, 80.9),
    "mfs-semcor": (67.6, 49.6, 73.1, 80.5),
    "leskext-emb": (69.8, 51.2, 51.7, 80.6),
    "IMS_semcor": (70.4, 56.1, 75.6, 82.9),
    "IMSemb-s_semcor": (71.9, 56.9, 75.9, 84.7),
    "context2vec_semcor": (71.0, 57.6, 75.2, 82.7),
}
# Same predictions as the paper's (D-010; the paper's own files), so the same
# F1 per PoS is expected. Our Lesk+emb is a different implementation (D-013).
MUST_MATCH_TABLE4 = ["wn-first-sense", "mfs-semcor", *PAPER_SYSTEMS]

POS_NAMES = {"NOUN": "Nomi", "VERB": "Verbi", "ADJ": "Aggettivi", "ADV": "Avverbi"}
LLM_SYSTEMS = ["llm-direct-minimal", "llm-direct-high", "agent-v1-deep-high",
               "agent-v2-react-high"]
# Requests per minute of the free plan for Gemma 4 (D-015).
FREE_REQUESTS_PER_MINUTE = 30

ROUTE_NAMES = {"monosemous": "Monosemiche", "agreement": "Accordo (accettate)",
               "disagreement": "Disaccordo (approfondite)"}


def latest_run(system: str, dataset: str, results_dir: Path = RESULTS_DIR) -> dict:
    """config.json of the most recent run of system on dataset, plus its folder."""
    found = None
    # Folder names start with the date and time, so sorting them sorts the runs.
    for run_dir in sorted(results_dir.glob(f"*_{system}_{dataset}")):
        config = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
        if config["system"] == system and config["dataset"] == dataset:
            found = {**config, "run_dir": run_dir}
    if found is None:
        raise FileNotFoundError(f"no run of {system} on {dataset} in {results_dir}")
    return found


def _table(title_cells: list[str], scores: dict, overall: dict, order: list[str],
           names: dict, paper: dict | None = None) -> list[str]:
    header = ["Sistema", *title_cells, "ALL"]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for system in ORDER:
        cells = [names[system]]
        for k, label in enumerate(order):
            cell = f"{scores[system][label].score.f1}"
            if paper and system in paper:
                cell += f" ({paper[system][k]})"
            cells.append(cell)
        cells.append(f"{overall[system].f1}")
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def correct_answers(gold_path: Path, predictions_path: Path) -> int:
    """Number of predictions that are one of the gold keys of their instance."""
    gold = load_gold(gold_path)
    predictions = load_gold(predictions_path)  # same format, one key per line
    return sum(keys[0] in gold[i] for i, keys in predictions.items())


def _cost_section(runs: dict, routes: dict[str, str], overall: dict) -> list[str]:
    calls = {s: load_calls(runs[s]["run_dir"] / "outcomes.jsonl") for s in LLM_SYSTEMS}
    costs = {s: total_cost(calls[s]) for s in LLM_SYSTEMS}
    n = len(routes)
    for s in LLM_SYSTEMS:
        if calls[s].keys() != routes.keys():
            raise RuntimeError(f"{s}: the run does not cover the instances of ALL")

    def tokens(c: Cost) -> int:
        return c.input_tokens + c.thoughts_tokens

    lines = [
        "## Costi dei sistemi LLM",
        "",
        "Richieste e token sommati dalle chiamate registrate in `outcomes.jsonl` (D-023), con i",
        "conteggi riportati dall'API. Si contano solo le chiamate riuscite, cioè quelle di un run",
        "senza errori di rete; non si contano i pochi token della risposta visibile (il numero",
        "del senso o la chiamata a un tool), che `outcomes.jsonl` non registra. Fra parentesi",
        f"la media per istanza, su tutte le {n:,} istanze di ALL. Le ore minime sono le richieste",
        f"divise per il limite gratuito di {FREE_REQUESTS_PER_MINUTE} richieste al minuto (D-015):",
        "un conto, non una misura; il limite sui token al minuto può allungarle.",
        "",
        ("| Sistema | Richieste | Token in ingresso | Token di ragionamento "
         "| Chiamate tagliate a 4096 token | Ore minime |"),
        "|---|---|---|---|---|---|",
    ]
    for s in LLM_SYSTEMS:
        c = costs[s]
        hours = c.requests / FREE_REQUESTS_PER_MINUTE / 60
        lines.append(
            f"| {RUN_SYSTEMS[s]} | {c.requests:,} ({c.requests / n:.2f}) "
            f"| {c.input_tokens:,} ({c.input_tokens / n:.0f}) "
            f"| {c.thoughts_tokens:,} ({c.thoughts_tokens / n:.0f}) | {c.cut:,} | {hours:.1f} |"
        )

    lines += [
        "",
        "### Per strada del router",
        "",
        "Media per istanza del gruppo: richieste, e token in ingresso + di ragionamento. Le",
        "monosemiche non costano nulla a nessun sistema: la risposta è l'unica candidata.",
        "",
        ("| Sistema | Accordo: richieste | Accordo: token | Disaccordo: richieste "
         "| Disaccordo: token |"),
        "|---|---|---|---|---|",
    ]
    for s in LLM_SYSTEMS:
        cells = []
        for label in ("agreement", "disagreement"):
            c = total_cost(calls[s], [i for i, r in routes.items() if r == label])
            cells += [f"{c.requests / c.instances:.2f}", f"{tokens(c) / c.instances:,.0f}"]
        lines.append(f"| {RUN_SYSTEMS[s]} | " + " | ".join(cells) + " |")

    base = LLM_SYSTEMS[0]
    correct = {}
    for s in LLM_SYSTEMS:
        correct[s] = correct_answers(ALL_GOLD, runs[s]["run_dir"] / "predictions.key")
        # The count must agree with the recall printed by the official scorer.
        if abs(100 * correct[s] / n - overall[s].recall) > 0.051:
            raise RuntimeError(f"{s}: {correct[s]} correct answers but recall {overall[s].recall}")
    lines += [
        "",
        "### Costo del guadagno",
        "",
        f"Rispetto al {RUN_SYSTEMS[base].lower()}: risposte giuste in più, e quanto costa",
        "ognuna in token (ingresso + ragionamento).",
        "",
        ("| Sistema | Risposte giuste | In più | Richieste in più | Token in più "
         "| Token in più per risposta giusta in più |"),
        "|---|---|---|---|---|---|",
    ]
    for s in LLM_SYSTEMS:
        if s == base:
            lines.append(f"| {RUN_SYSTEMS[s]} | {correct[s]:,} | - | - | - | - |")
            continue
        gained = correct[s] - correct[base]
        extra = tokens(costs[s]) - tokens(costs[base])
        per_gain = f"{extra / gained:,.0f}" if gained > 0 else "-"
        lines.append(
            f"| {RUN_SYSTEMS[s]} | {correct[s]:,} | {gained:+,} "
            f"| {costs[s].requests - costs[base].requests:+,} | {extra:+,} | {per_gain} |"
        )
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=Path("docs/BREAKDOWN.md"),
                        help="Markdown file to write (default: docs/BREAKDOWN.md)")
    args = parser.parse_args()

    instances = list(load_corpus(ALL_DIR / "ALL.data.xml").instances())
    wordnet = load_wordnet()
    runs = {system: latest_run(system, "ALL") for system in RUN_SYSTEMS}

    routes = route_labels(runs["agent-v2-react-high"]["run_dir"] / "outcomes.jsonl")
    if routes != route_labels(runs["agent-v1-deep-high"]["run_dir"] / "outcomes.jsonl"):
        raise RuntimeError("agents v1 and v2 disagree on the router's route of some instance")
    groupings = {
        "pos": (pos_labels(instances), POS_LABELS),
        "polysemy": (polysemy_labels(instances, wordnet), POLYSEMY_LABELS),
        "route": (routes, ROUTE_LABELS),
    }

    predictions = {system: runs[system]["run_dir"] / "predictions.key" for system in RUN_SYSTEMS}
    for name in PAPER_SYSTEMS:
        predictions[name] = FRAMEWORK / "Output_Systems_ALL" / f"{name}.key"
    names = {**RUN_SYSTEMS, **PAPER_SYSTEMS}

    overall = {system: run_scorer(ALL_GOLD, predictions[system])[0] for system in ORDER}
    scores = {grouping: {} for grouping in groupings}
    for grouping, (labels, order) in groupings.items():
        for system in ORDER:
            scores[grouping][system] = score_groups(ALL_GOLD, predictions[system], labels, order)
            print(grouping, system, {k: v.score.f1 for k, v in scores[grouping][system].items()})

    mismatches = [
        f"{names[system]} {POS_NAMES[pos]}: {scores['pos'][system][pos].score.f1} "
        f"invece di {PAPER_TABLE4[system][k]}"
        for system in MUST_MATCH_TABLE4
        for k, pos in enumerate(POS_LABELS)
        if scores["pos"][system][pos].score.f1 != PAPER_TABLE4[system][k]
    ]
    check = ("tutte le 20 F1 coincidono con la Tabella 4." if not mismatches
             else "**differenze:** " + "; ".join(mismatches) + ".")

    def counted(grouping: str, display: dict | None = None) -> list[str]:
        labels, order = groupings[grouping]
        counts = label_counts(labels, order)
        return [f"{(display or {}).get(label, label)} ({counts[label]:,})" for label in order]

    git = git_state()
    status = ("**attenzione: c'erano modifiche non committate, questi numeri non sono citabili**"
              if git["git_dirty"] else "nessuna modifica non committata")
    lines = [
        "# Breakdown dei risultati su ALL",
        "",
        "Documento generato da `uv run python scripts/breakdown.py`: non modificarlo a mano,",
        "rilancia lo script. Nessun sistema viene rieseguito e nessuna richiesta va all'API.",
        "",
        f"- Data: {date.today().isoformat()}",
        f"- Commit: `{git['git_commit']}` ({status})",
        "- F1 calcolata con lo scorer ufficiale `Scorer.java` su ogni sottoinsieme: file gold e",
        "  file di predizioni ridotti alle sole istanze del gruppo (D-022). Un'istanza senza",
        "  risposta conta come errore (abbassa la recall).",
        "- Fra parentesi il numero di istanze di ogni gruppo; l'ultima colonna è la F1 su tutto ALL.",
        "- Predizioni: l'ultimo run su ALL di ogni sistema in `results/` (elenco in fondo); IMS,",
        "  IMS-s+emb e Context2Vec dai file del paper in `Output_Systems_ALL/` (addestrati su SemCor).",
        "",
        "## Per parte del discorso",
        "",
        "Fra parentesi nelle celle la F1 della Tabella 4 di Raganato et al. (2017), dove esiste.",
        "Primo senso di WordNet e MFS danno le stesse risposte del paper (D-010) e IMS,",
        "IMS-s+emb e Context2Vec sono i file del paper, quindi le loro F1 devono coincidere:",
        f"verifica, {check} Il nostro Lesk esteso + embeddings è un'implementazione diversa",
        "da quella del paper (D-013), quindi non deve coincidere.",
        "",
        *_table(counted("pos", POS_NAMES), scores["pos"], overall, list(POS_LABELS),
                names, PAPER_TABLE4),
        "",
        "## Per polisemia",
        "",
        "Gruppi per numero di sensi candidati in WordNet, come in `docs/DATA_NOTES.md`.",
        "",
        *_table(counted("polysemy"), scores["polysemy"], overall, list(POLYSEMY_LABELS), names),
        "",
        "## Per strada del router",
        "",
        "La strada che il router degli agenti v1 e v2 dà a ogni istanza (è la stessa per",
        "entrambi): una sola candidata, accordo fra risposta veloce, voto MFS e voto",
        "Lesk + embeddings (risposta accettata), oppure disaccordo (approfondimento in v1,",
        "ciclo ReAct in v2). Dipende solo dall'istanza, quindi divide anche gli altri sistemi:",
        "gli agenti differiscono dal prompt diretto spento solo sulle istanze in disaccordo.",
        "",
        *_table(counted("route", ROUTE_NAMES), scores["route"], overall, list(ROUTE_LABELS),
                names),
        "",
        *_cost_section(runs, routes, overall),
        "",
        "## Run usati",
        "",
        "| Sistema | Cartella in `results/` | Commit del run |",
        "|---|---|---|",
    ]
    for system, run in runs.items():
        v = run["versions"]
        commit = v["git_commit"][:7] + (" (modifiche non committate)" if v["git_dirty"] else "")
        lines.append(f"| {RUN_SYSTEMS[system]} | `{run['run_dir'].name}` | `{commit}` |")
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nVerifica Tabella 4: {check}\nWritten {args.output}")


if __name__ == "__main__":
    main()
