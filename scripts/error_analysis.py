"""Automatic part of the error analysis on ALL, written to docs/ERRORS.md.

See docs/DECISIONS.md, D-027. Nothing is run again: the predictions come from
the most recent run on ALL of each system in results/. For every wrong answer:

- how close the wrong sense is to the gold one in WordNet (src/wsd_agent/errors.py),
  against what a random wrong sense of the same instance would give;
- whether it is WordNet's first sense or the most frequent sense in SemCor,
  and whether the gold sense is ever seen in SemCor.

For the instances that v2 sends to the ReAct loop, it also compares the fast
answer (the direct prompt with thinking off, checked against the
llm-direct-minimal run) with the final answer: how often the loop corrects it
and how often it spoils it.

It also counts the categories of the annotated sample of v2 errors
(docs/error_annotations.csv, from scripts/error_sample.py), with an estimate
for all the errors of v2 that weighs each stratum by its size.

Usage:
    uv run python scripts/error_analysis.py
    uv run python scripts/error_analysis.py --output docs/ERRORS.md
"""

import argparse
import csv
import json
from collections import Counter
from datetime import date
from pathlib import Path

from wsd_agent.baselines import SemCorMFS
from wsd_agent.corpus import load_corpus
from wsd_agent.errors import (
    CATEGORIES,
    RELATIONS,
    STRATA,
    chance_relations,
    error_relation,
    mean_shares,
    shares,
    stratified_shares,
)
from wsd_agent.gold import load_gold
from wsd_agent.predictions import REPO_ROOT, git_state, latest_run
from wsd_agent.wordnet import candidates, load_wordnet

FRAMEWORK = REPO_ROOT / "data/WSD_Evaluation_Framework"
ALL_DIR = FRAMEWORK / "Evaluation_Datasets/ALL"
SEMCOR_DIR = FRAMEWORK / "Training_Corpora/SemCor"
ANNOTATIONS = REPO_ROOT / "docs/error_annotations.csv"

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
STRATUM_NAMES = {"accepted": "Accettate", "loop": "Ciclo ReAct", "fallback": "Ripiego"}
CATEGORY_NAMES = {
    "fine-grained": ("Grana fine",
                     "anche la risposta si regge: un annotatore potrebbe esitare fra i due sensi"),
    "questionable-gold": ("Gold discutibile", "la risposta è giusta almeno quanto il gold"),
    "insufficient-context": ("Contesto insufficiente",
                             "per decidere serve il resto del documento, che il modello non vede"),
    "misleading-tool": ("Tool fuorviante",
                        "un tool ha spinto verso un senso chiaramente peggiore del gold"),
    "frequency-bias": ("Senso frequente",
                       "il contesto indica il gold, ma viene scelto il senso più frequente"),
    "dataset-error": ("Errore del dataset", "il gold è palesemente sbagliato"),
    "model-error": ("Errore del modello",
                    "contesto sufficiente e nessun tool responsabile, ma la scelta è sbagliata"),
}


def _annotations(main_errors: set[str], raw_routes: dict[str, str]) -> dict[str, list[str]]:
    """Categories of the annotated sample by stratum, checked against the v2 run."""
    stratum_of = {route: s for s, routes in STRATA.items() for route in routes}
    with open(ANNOTATIONS, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    by_stratum: dict[str, list[str]] = {s: [] for s in STRATA}
    for r in rows:
        i = r["instance_id"]
        if i not in main_errors:
            raise RuntimeError(f"{ANNOTATIONS.name}: {i} is not an error of the v2 run")
        if r["stratum"] != stratum_of.get(raw_routes[i]):
            raise RuntimeError(f"{ANNOTATIONS.name}: {i} is not in stratum {r['stratum']}")
        if r["category"] not in CATEGORIES:
            raise RuntimeError(f"{ANNOTATIONS.name}: {i} has category {r['category']!r}")
        by_stratum[r["stratum"]].append(r["category"])
    return by_stratum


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
    raw_routes, fast = {}, {}
    with open(runs[MAIN]["run_dir"] / "outcomes.jsonl", encoding="utf-8") as f:
        for line in f:
            o = json.loads(line)
            raw_routes[o["instance_id"]] = o["route"]
            fast[o["instance_id"]] = o.get("fast_answer")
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

    # What the ReAct loop does to the fast answer. The fast answer is the direct prompt
    # with thinking off (src/wsd_agent/agent.py): checked against the llm-direct-minimal run.
    minimal = predictions["llm-direct-minimal"]
    fast_keys = {i: keys[i][n - 1] for i, n in fast.items() if n is not None}
    if any(minimal.get(i) != k for i, k in fast_keys.items()):
        raise RuntimeError("the fast answers differ from the llm-direct-minimal run")
    # Without a valid fast answer (not a sense number) the direct prompt has no answer either.
    if any(i in minimal for i in fast if i not in fast_keys and raw_routes[i] != "monosemous"):
        raise RuntimeError("llm-direct-minimal answers where the fast answer is missing")
    loop = [i for i, r in raw_routes.items() if r == "agent"]

    def fast_outcome(i: str) -> str:
        if i not in fast_keys:
            return "none"
        return "right" if fast_keys[i] in gold[i] else "wrong"

    switches = Counter((fast_outcome(i), predictions[MAIN].get(i) in gold[i]) for i in loop)
    fast_right = switches[("right", True)] + switches[("right", False)]
    final_right = sum(n for (_, final), n in switches.items() if final)
    switch_rows = [
        f"| {label} | {_int(switches[key])} | {_pct(switches[key] / len(loop))} |"
        for label, key in (
            ("giusta → giusta", ("right", True)),
            ("giusta → sbagliata (il ciclo la rovina)", ("right", False)),
            ("sbagliata → giusta (il ciclo la corregge)", ("wrong", True)),
            ("sbagliata → sbagliata", ("wrong", False)),
            ("non valida → giusta", ("none", True)),
            ("non valida → sbagliata", ("none", False)),
        )
    ]
    if sum(switches.values()) != len(loop):
        raise RuntimeError("the rows of the loop table do not add up")
    # The same split for the instances right for only one of v2 and the direct prompt
    # (the counts of the McNemar test in docs/SIGNIFICANCE.md).
    only_v2 = [i for i in gold
               if predictions[MAIN].get(i) in gold[i] and minimal.get(i) not in gold[i]]
    only_minimal = [i for i in gold
                    if minimal.get(i) in gold[i] and predictions[MAIN].get(i) not in gold[i]]
    in_loop = set(loop)
    outside = Counter(raw_routes[i] for i in only_v2 + only_minimal if i not in in_loop)

    # Categories of the annotated sample, and their estimated share of all the v2 errors.
    sample = _annotations(main_wrong, raw_routes)
    population = {s: sum(raw_routes[i] in routes for i in main_errors)
                  for s, routes in STRATA.items()}
    if sum(population.values()) != len(main_errors):
        raise RuntimeError("the strata do not cover the errors of v2")
    estimate = stratified_shares(sample, population, CATEGORIES)
    n_sample = sum(len(v) for v in sample.values())
    category_rows = []
    for c in CATEGORIES:
        counts = [sample[s].count(c) for s in STRATA]
        category_rows.append(
            f"| {CATEGORY_NAMES[c][0]} | " + " | ".join(map(str, counts))
            + f" | {sum(counts)} | {_pct(estimate[c])} |")
    category_rows.append(
        "| **Totale** | " + " | ".join(str(len(sample[s])) for s in STRATA)
        + f" | {n_sample} | 100,0 |")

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
        "## Cosa fa il ciclo ReAct alla risposta veloce",
        "",
        "La risposta veloce è il prompt diretto con il ragionamento spento: per ogni istanza",
        "è identica alla risposta del run `llm-direct-minimal` (verificato). Per le",
        f"{_int(len(loop))} istanze che il router manda nel ciclo, risposta veloce contro finale.",
        "Una risposta veloce non valida (non è un numero di senso) manda sempre nel ciclo, e lì",
        "anche il prompt spento non ha risposta.",
        "",
        "| Risposta veloce → risposta finale | Istanze | % del ciclo |",
        "|---|---|---|",
        *switch_rows,
        "",
        (f"Nel ciclo la risposta veloce è giusta in {_int(fast_right)} istanze "
         f"({_pct(fast_right / len(loop))}%), la risposta finale in {_int(final_right)} "
         f"({_pct(final_right / len(loop))}%): il ciclo corregge"),
        (f"{_int(switches[('wrong', True)])} risposte sbagliate, ne rovina "
         f"{_int(switches[('right', False)])} giuste e risponde giusto a "
         f"{_int(switches[('none', True)])} delle {_int(len(loop) - len(fast_keys.keys() & in_loop))} "
         "senza risposta veloce valida:"),
        f"{_int(final_right - fast_right)} giuste in più.",
        "",
        (f"Su tutto ALL le istanze giuste solo per la v2 sono {_int(len(only_v2))}, di cui "
         f"{_int(len(in_loop & set(only_v2)))} dal ciclo, e quelle giuste solo per il prompt spento"),
        (f"{_int(len(only_minimal))}, di cui {_int(len(in_loop & set(only_minimal)))} dal ciclo: "
         "sono i conteggi del test di McNemar in `docs/SIGNIFICANCE.md`. Fuori dal"),
        "ciclo le differenze vengono da: "
        + ", ".join(f"{ROUTE_NAMES[r].lower()} ({_int(n)})" for r, n in outside.most_common())
        + ".",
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
        "## Campione annotato degli errori della v2 (parte qualitativa)",
        "",
        (f"{n_sample} errori della v2 estratti a caso per strada (D-027), letti uno per uno: "
         "le schede sono in"),
        "`docs/ERROR_CARDS.md`, la categoria e la motivazione di ogni errore in",
        "`docs/error_annotations.csv`. Una sola categoria principale per errore:",
        "",
        *(f"- **{name}**: {desc}{'.' if k == len(CATEGORY_NAMES) - 1 else ';'}"
          for k, (name, desc) in enumerate(CATEGORY_NAMES.values())),
        "",
        "Gli strati sono campionati con frazioni diverse: "
        + ", ".join(f"{len(sample[s])} errori su {_int(population[s])} ({STRATUM_NAMES[s][0].lower() + STRATUM_NAMES[s][1:]})"
                    for s in STRATA) + ".",
        "La stima su tutti gli errori pesa ogni strato con la sua quota di errori: per la categoria c,",
        "somma sugli strati s di (errori in s / errori totali) × (quota di c nel campione di s).",
        "Con 60 errori la stima è grossolana: serve a vedere l'ordine di grandezza.",
        "",
        "| Categoria | " + " | ".join(STRATUM_NAMES[s] for s in STRATA)
        + " | Campione | Stima su tutti gli errori (%) |",
        "|---|" + "---|" * (len(STRATA) + 2),
        *category_rows,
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
