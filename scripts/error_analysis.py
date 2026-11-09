"""Automatic part of the error analysis on ALL, written to docs/ERRORS.md.

See docs/DECISIONS.md, D-027. Nothing is run again: the predictions come from
the most recent run on ALL of each system in results/. For every wrong answer:

- how close the wrong sense is to the gold one in WordNet (src/wsd_agent/errors.py),
  against what a random wrong sense of the same instance would give;
- whether it is WordNet's first sense or the most frequent sense in SemCor,
  and whether the gold sense is ever seen in SemCor.

Usage:
    uv run python scripts/error_analysis.py
    uv run python scripts/error_analysis.py --output docs/ERRORS.md
"""

import argparse
import json
from collections import Counter
from datetime import date
from pathlib import Path

from wsd_agent.baselines import SemCorMFS
from wsd_agent.corpus import load_corpus
from wsd_agent.errors import (
    RELATIONS,
    chance_relations,
    error_relation,
    mean_shares,
    shares,
)
from wsd_agent.gold import load_gold
from wsd_agent.predictions import REPO_ROOT, git_state, latest_run
from wsd_agent.wordnet import candidates, load_wordnet

FRAMEWORK = REPO_ROOT / "data/WSD_Evaluation_Framework"
ALL_DIR = FRAMEWORK / "Evaluation_Datasets/ALL"
SEMCOR_DIR = FRAMEWORK / "Training_Corpora/SemCor"

SYSTEMS = {
    "mfs-semcor": "MFS su SemCor",
    "leskext-emb": "Lesk esteso + embeddings",
    "llm-direct-minimal": "Prompt diretto, ragionamento spento",
    "llm-direct-high": "Prompt diretto, ragionamento acceso",
    "agent-v1-deep-high": "Agente v1, ragionamento acceso",
    "agent-v2-react-high": "Agente v2 ReAct, ragionamento acceso",
}
MAIN = "agent-v2-react-high"
# PoS where WordNet has a hierarchy (hypernyms; clusters for adjectives).
HIERARCHY_POS = ("NOUN", "VERB")
POS_NAMES = {"NOUN": "Nomi", "VERB": "Verbi", "ADJ": "Aggettivi", "ADV": "Avverbi"}
RELATION_NAMES = {
    "same-synset": "Stesso synset",
    "parent-child": "Genitore-figlio",
    "sisters": "Fratelli",
    "same-supersense": "Stesso supersenso",
    "unrelated": "Supersenso diverso",
}
# Routes of the v2 outcomes (src/wsd_agent/agent.py), in table order.
ROUTE_NAMES = {
    "monosemous": "Monosemiche",
    "accepted": "Accettate (risposta veloce = MFS = Lesk+emb)",
    "agent": "Ciclo ReAct, risposta data",
    "fallback": "Ciclo tagliato, risposta veloce",
    "no-evidence": "Ciclo tagliato o non valido, prompt senza indizi",
    "no-answer": "Senza risposta",
}
TOP_LEMMAS = 15


def _pct(x: float) -> str:
    return f"{100 * x:.1f}".replace(".", ",")


def _int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _relation_table(rows: list[tuple[str, int, dict[str, float]]], first: str) -> list[str]:
    header = [first, "Errori", *(RELATION_NAMES[r] for r in RELATIONS)]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for label, n, dist in rows:
        lines.append(f"| {label} | {_int(n)} | " + " | ".join(_pct(dist[r]) for r in RELATIONS) + " |")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=Path("docs/ERRORS.md"),
                        help="Markdown file to write (default: docs/ERRORS.md)")
    args = parser.parse_args()

    wordnet = load_wordnet()
    gold = load_gold(ALL_DIR / "ALL.gold.key.txt")
    instances = {i.id: i for i in load_corpus(ALL_DIR / "ALL.data.xml").instances()}
    keys = {i: [c.key for c in candidates(wordnet, x.lemma, x.pos)] for i, x in instances.items()}
    semcor = SemCorMFS(load_corpus(SEMCOR_DIR / "semcor.data.xml"),
                       load_gold(SEMCOR_DIR / "semcor.gold.key.txt"))
    runs = {s: latest_run(s, "ALL") for s in SYSTEMS}
    predictions = {s: {i: k[0] for i, k in load_gold(r["run_dir"] / "predictions.key").items()}
                   for s, r in runs.items()}
    polysemous = [i for i in gold if len(keys[i]) > 1]

    def errors(system: str) -> list[str]:
        p = predictions[system]
        return [i for i in polysemous if i in p and p[i] not in gold[i]]

    def relations(ids: list[str], system: str) -> list[str]:
        return [error_relation(wordnet, predictions[system][i], gold[i]) for i in ids]

    def chance(ids: list[str]) -> dict[str, float]:
        return mean_shares([chance_relations(wordnet, keys[i], gold[i]) for i in ids])

    def hierarchy(ids: list[str]) -> list[str]:
        return [i for i in ids if instances[i].pos in HIERARCHY_POS]

    # Errors of v2 by route (the raw routes of its outcomes, not the three groups of D-022).
    raw_routes = {}
    with open(runs[MAIN]["run_dir"] / "outcomes.jsonl", encoding="utf-8") as f:
        for line in f:
            o = json.loads(line)
            raw_routes[o["instance_id"]] = o["route"]
    if raw_routes.keys() != gold.keys():
        raise RuntimeError("the v2 run does not cover the instances of ALL")
    unknown = set(raw_routes.values()) - set(ROUTE_NAMES)
    if unknown:
        raise RuntimeError(f"unknown routes: {sorted(unknown)}")
    main_errors = errors(MAIN)
    main_wrong = set(main_errors)
    unanswered = [i for i in gold if i not in predictions[MAIN]]
    route_rows = []
    for route, name in ROUTE_NAMES.items():
        ids = [i for i, r in raw_routes.items() if r == route]
        wrong = sum(i in main_wrong or i in unanswered for i in ids)
        route_rows.append(f"| {name} | {_int(len(ids))} | {_int(wrong)} "
                          f"| {_pct(wrong / len(ids)) if ids else '-'} |")
    total_wrong = len(main_errors) + len(unanswered)

    # Closeness in WordNet, per system on nouns and verbs.
    system_rows, chance_rows = [], []
    for s, name in SYSTEMS.items():
        ids = hierarchy(errors(s))
        system_rows.append((name, len(ids), shares(relations(ids, s))))
        chance_rows.append((name, len(ids), chance(ids)))
        print(s, len(ids), {r: round(v, 3) for r, v in system_rows[-1][2].items()})
    pos_rows = []
    for pos, name in POS_NAMES.items():
        ids = [i for i in main_errors if instances[i].pos == pos]
        pos_rows.append((f"{name}, risposte della v2", len(ids), shares(relations(ids, MAIN))))
        pos_rows.append((f"{name}, a caso", len(ids), chance(ids)))

    # Frequency: first sense, MFS, gold never seen in SemCor.
    def mfs(i: str) -> str | None:
        return semcor.sense_for(instances[i].lemma, instances[i].pos, wordnet)

    def gold_unseen(i: str) -> bool:
        x = instances[i]
        return all(semcor.sense_count(x.lemma, x.pos, k) == 0 for k in gold[i])

    main_right = [i for i in polysemous if predictions[MAIN].get(i) in gold[i]]
    freq_rows = []
    for label, ids, with_answer in (
        ("Tutte le polisemiche", polysemous, False),
        ("Giuste per la v2", main_right, True),
        ("Sbagliate dalla v2 (con risposta)", main_errors, True),
        ("di cui accettate", [i for i in main_errors if raw_routes[i] == "accepted"], True),
        ("di cui dal ciclo ReAct o dal ripiego",
         [i for i in main_errors if raw_routes[i] != "accepted"], True),
    ):
        n = len(ids)
        first = sum(predictions[MAIN][i] == keys[i][0] for i in ids) if with_answer else None
        is_mfs = sum(predictions[MAIN][i] == mfs(i) for i in ids) if with_answer else None
        gold_first = sum(keys[i][0] in gold[i] for i in ids)
        unseen = sum(gold_unseen(i) for i in ids)
        cells = [label, _int(n),
                 _pct(first / n) if first is not None else "-",
                 _pct(is_mfs / n) if is_mfs is not None else "-",
                 _pct(gold_first / n), _pct(unseen / n)]
        freq_rows.append("| " + " | ".join(cells) + " |")

    # Lemmas with the most errors of v2.
    by_lemma = Counter((instances[i].lemma, instances[i].pos) for i in main_errors)
    seen = Counter((instances[i].lemma, instances[i].pos) for i in gold)
    n_senses = {(instances[i].lemma, instances[i].pos): len(keys[i]) for i in gold}
    lemma_rows = [
        f"| {lemma} | {POS_NAMES[pos].lower()} | {n_senses[(lemma, pos)]} "
        f"| {_int(seen[(lemma, pos)])} | {_int(n)} |"
        for (lemma, pos), n in by_lemma.most_common(TOP_LEMMAS)
    ]

    git = git_state()
    status = ("**attenzione: c'erano modifiche non committate, questi numeri non sono citabili**"
              if git["git_dirty"] else "nessuna modifica non committata")
    names = list(RELATION_NAMES.values())
    lines = [
        "# Error analysis su ALL: parte automatica",
        "",
        "Documento generato da `uv run python scripts/error_analysis.py`: non modificarlo a mano,",
        "rilancia lo script. Nessun sistema viene rieseguito e nessuna richiesta va all'API.",
        "",
        f"- Data: {date.today().isoformat()}",
        f"- Commit: `{git['git_commit']}` ({status})",
        "- Predizioni: l'ultimo run su ALL di ogni sistema in `results/` (elenco in fondo).",
        "- Un errore è una risposta che non è fra le chiavi gold dell'istanza (D-026). Le",
        "  monosemiche non si possono sbagliare; le istanze senza risposta sono contate a parte.",
        "",
        "## Errori dell'agente v2 per strada",
        "",
        (f"La v2 sbaglia {_int(len(main_errors))} istanze e ne lascia {_int(len(unanswered))} "
         f"senza risposta: {_int(total_wrong)} su {_int(len(gold))}."),
        "",
        "| Strada | Istanze | Sbagliate o senza risposta | % |",
        "|---|---|---|---|",
        *route_rows,
        "",
        "## Quanto è vicino in WordNet il senso sbagliato",
        "",
        "Relazione fra il senso scelto e il senso gold, dalla più vicina alla più lontana (D-027):",
        f"{', '.join(names[:-1]).lower()}, {names[-1].lower()}. Genitore-figlio: uno è",
        "l'iperonimo diretto dell'altro. Fratelli: hanno un iperonimo diretto in comune. Stesso",
        "supersenso: stesso file lessicografico (per esempio `verb.change`, il campo dopo il `%`",
        "della sense key). Con più chiavi gold conta la relazione più vicina.",
        "",
        "### Per sistema, su nomi e verbi (percentuali sugli errori)",
        "",
        "Solo nomi e verbi, dove WordNet ha una gerarchia di iperonimi.",
        "",
        *_relation_table(system_rows, "Sistema"),
        "",
        "**A caso**: sulle stesse istanze sbagliate, la quota di ogni relazione fra tutti i sensi",
        "candidati sbagliati, cioè cosa darebbe un sistema che sceglie a caso un senso sbagliato.",
        "",
        *_relation_table(chance_rows, "Istanze sbagliate da"),
        "",
        "### Agente v2, per parte del discorso",
        "",
        "Per gli aggettivi satellite il genitore è l'aggettivo testa del gruppo (per esempio",
        "*past* per *ancient* nel senso \"belonging to times long past\"). Quasi tutti gli",
        "aggettivi sono in `adj.all` e tutti gli avverbi in `adv.all`, e gli avverbi non hanno",
        "iperonimi: per loro il supersenso non distingue nulla.",
        "",
        *_relation_table(pos_rows, "Gruppo"),
        "",
        "## Frequenza dei sensi",
        "",
        "Per ogni gruppo di istanze polisemiche: quante volte la risposta della v2 è il primo",
        "senso di WordNet o il senso più frequente in SemCor (MFS), quante volte il gold contiene",
        "il primo senso di WordNet e quante volte nessun senso gold compare mai in SemCor per",
        "quel lemma.",
        "",
        "| Gruppo | Istanze | Risposta = senso 1 | Risposta = MFS | Gold = senso 1 | Gold mai in SemCor |",
        "|---|---|---|---|---|---|",
        *freq_rows,
        "",
        f"## I {TOP_LEMMAS} lemmi con più errori della v2",
        "",
        "| Lemma | PoS | Sensi candidati | Istanze in ALL | Errori della v2 |",
        "|---|---|---|---|---|",
        *lemma_rows,
        "",
        "## Run usati",
        "",
        "| Sistema | Cartella in `results/` | Commit del run |",
        "|---|---|---|",
    ]
    for s, run in runs.items():
        v = run["versions"]
        commit = v["git_commit"][:7] + (" (modifiche non committate)" if v["git_dirty"] else "")
        lines.append(f"| {SYSTEMS[s]} | `{run['run_dir'].name}` | `{commit}` |")
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Written {args.output}")


if __name__ == "__main__":
    main()
