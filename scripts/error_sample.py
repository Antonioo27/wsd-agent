"""Sample of errors of agent v2 on ALL for the qualitative analysis (D-027, part 2).

Draws a stratified random sample of the wrong answers of the latest v2 run on
ALL (fixed seed) and writes one card per error to docs/ERROR_CARDS.md: the
sentence as the model saw it, the candidate senses with their glosses, the
gold and the chosen sense, the fast answer and the router votes, every tool
call of the ReAct loop with its output, and the WordNet relation of part 1.

It also writes docs/error_annotations.csv with one row per error and empty
"category" and "note" columns, to be filled by hand. An existing CSV is never
overwritten: it holds the annotations.

Usage:
    uv run python scripts/error_sample.py
"""

import csv
import json

from wsd_agent.corpus import load_corpus
from wsd_agent.errors import error_relation, stratified_sample
from wsd_agent.gold import load_gold
from wsd_agent.predictions import REPO_ROOT, git_state, latest_run
from wsd_agent.wordnet import candidates, load_wordnet

ALL_DIR = REPO_ROOT / "data/WSD_Evaluation_Framework/Evaluation_Datasets/ALL"
CARDS = REPO_ROOT / "docs/ERROR_CARDS.md"
ANNOTATIONS = REPO_ROOT / "docs/error_annotations.csv"
SYSTEM = "agent-v2-react-high"
SEED = 27  # D-027
# Strata of the sample (D-027): routes of the v2 outcomes in each one.
STRATA = {
    "accepted": ("accepted",),
    "loop": ("agent",),
    "fallback": ("fallback", "no-evidence"),
}
SIZES = {"accepted": 20, "loop": 30, "fallback": 10}
STRATUM_NAMES = {
    "accepted": "accettata (risposta veloce = MFS = Lesk+emb)",
    "loop": "ciclo ReAct, risposta data",
    "fallback": "ripiego dopo un ciclo tagliato o non valido",
}
CSV_FIELDS = ["instance_id", "stratum", "lemma", "pos", "gold", "predicted",
              "relation", "category", "note"]


def _sentence(instance) -> str:
    tokens = [t.text for t in instance.sentence.tokens]
    tokens[instance.index] = f"[{tokens[instance.index]}]"
    return " ".join(tokens)


def _tool_lines(outcome: dict) -> list[str]:
    lines = []
    for turn in outcome.get("conversation") or []:
        if turn["role"] == "model" and turn.get("tool_calls"):
            for call in turn["tool_calls"]:
                args = ", ".join(f"{k}={v}" for k, v in call["args"].items())
                lines.append(f"- **{call['name']}**({args})")
        elif turn["role"] == "tool":
            lines += ["", "  ```", *(f"  {x}" for x in turn["content"].splitlines()), "  ```"]
    return lines


def main() -> None:
    wordnet = load_wordnet()
    gold = load_gold(ALL_DIR / "ALL.gold.key.txt")
    instances = {i.id: i for i in load_corpus(ALL_DIR / "ALL.data.xml").instances()}
    run = latest_run(SYSTEM, "ALL")
    predictions = {i: k[0] for i, k in load_gold(run["run_dir"] / "predictions.key").items()}
    with open(run["run_dir"] / "outcomes.jsonl", encoding="utf-8") as f:
        outcomes = {o["instance_id"]: o for o in map(json.loads, f)}

    wrong = [i for i, k in predictions.items() if k not in gold[i]]
    groups = {s: [i for i in wrong if outcomes[i]["route"] in routes]
              for s, routes in STRATA.items()}
    sample = stratified_sample(groups, SIZES, SEED)

    git = git_state()
    status = ("**attenzione: c'erano modifiche non committate**"
              if git["git_dirty"] else "nessuna modifica non committata")
    lines = [
        "# Schede degli errori dell'agente v2 (campione)",
        "",
        "Documento generato da `uv run python scripts/error_sample.py`: non modificarlo a mano.",
        "Le annotazioni vanno in `docs/error_annotations.csv` (D-027).",
        "",
        f"- Commit: `{git['git_commit']}` ({status})",
        f"- Run: `{run['run_dir'].name}`",
        f"- Campione casuale con seed {SEED}, stratificato per strada: "
        + ", ".join(f"{SIZES[s]} su {len(groups[s])} {STRATUM_NAMES[s]}" for s in STRATA) + ".",
        "- In ogni scheda: la frase come la vede il modello, con la parola fra parentesi quadre;",
        "  i sensi candidati (G = gold, X = risposta della v2); i voti del router; le chiamate",
        "  ai tool del ciclo ReAct con il loro output.",
        "",
    ]
    rows = []
    number = 0
    for stratum in STRATA:
        name = STRATUM_NAMES[stratum]
        lines += [f"## {name[0].upper()}{name[1:]}", ""]
        for i in sample[stratum]:
            number += 1
            x, o = instances[i], outcomes[i]
            senses = candidates(wordnet, x.lemma, x.pos)
            gold_numbers = [c.sense_number for c in senses if c.key in gold[i]]
            chosen = next(c.sense_number for c in senses if c.key == predictions[i])
            rel = error_relation(wordnet, predictions[i], gold[i])
            lines += [
                f"### {number}. {x.lemma} ({x.pos.lower()}), `{i}`",
                "",
                f"> {_sentence(x)}",
                "",
                (f"- Gold: senso {', '.join(map(str, gold_numbers))}; risposta: senso {chosen}; "
                 f"relazione in WordNet: {rel}"),
                f"- Risposta veloce: {o['fast_answer']}; voto MFS: {o['mfs_vote']}; "
                f"voto Lesk+emb: {o['lesk_emb_vote']}; strada: {o['route']}"
                + (f" ({o['agent_status']})" if o.get("agent_status") else ""),
                "",
                "| | Senso | Synset | Definizione |",
                "|---|---|---|---|",
            ]
            for c in senses:
                mark = ("G" if c.sense_number in gold_numbers else "") + (
                    "X" if c.sense_number == chosen else "")
                definition = c.definition.replace("|", "\\|")
                lines.append(f"| {mark} | {c.sense_number} | {c.synset} | {definition} |")
            tools = _tool_lines(o)
            if tools:
                lines += ["", "Chiamate ai tool:", "", *tools]
            lines.append("")
            rows.append({"instance_id": i, "stratum": stratum, "lemma": x.lemma,
                         "pos": x.pos, "gold": " ".join(map(str, gold_numbers)),
                         "predicted": chosen, "relation": rel, "category": "", "note": ""})

    CARDS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Written {CARDS} ({number} cards)")
    if ANNOTATIONS.exists():
        with open(ANNOTATIONS, encoding="utf-8", newline="") as f:
            ids = [r["instance_id"] for r in csv.DictReader(f)]
        if ids != [r["instance_id"] for r in rows]:
            raise RuntimeError(f"{ANNOTATIONS} holds a different sample: not overwritten")
        print(f"{ANNOTATIONS} already exists: kept")
    else:
        with open(ANNOTATIONS, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        print(f"Written {ANNOTATIONS}")


if __name__ == "__main__":
    main()
