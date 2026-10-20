"""Print descriptive statistics of the WSD datasets as Markdown tables.

Usage:
    uv run python scripts/dataset_stats.py            # evaluation datasets + SemCor
    uv run python scripts/dataset_stats.py --no-semcor
"""

import argparse
from pathlib import Path

from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.stats import POLYSEMY_BINS, POS_TAGS, DatasetStats, compute_stats
from wsd_agent.wordnet import load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"
EVAL_DATASETS = ["senseval2", "senseval3", "semeval2007", "semeval2013", "semeval2015", "ALL"]


def dataset_paths(include_semcor: bool) -> list[tuple[str, Path, Path]]:
    paths = [
        (name, FRAMEWORK / f"Evaluation_Datasets/{name}/{name}.data.xml",
         FRAMEWORK / f"Evaluation_Datasets/{name}/{name}.gold.key.txt")
        for name in EVAL_DATASETS
    ]
    if include_semcor:
        semcor = FRAMEWORK / "Training_Corpora/SemCor"
        paths.append(("SemCor", semcor / "semcor.data.xml", semcor / "semcor.gold.key.txt"))
    return paths


def table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def percent(part: int, total: int) -> str:
    return f"{part:,} ({100 * part / total:.1f}%)"


def print_tables(all_stats: list[DatasetStats]) -> None:
    print("## Size and variety\n")
    print(table(
        ["Dataset", "Docs", "Sentences", "Tokens", "Instances", "Multi-gold",
         "Word types", "Sense types", "Ambiguity"],
        [[s.name, f"{s.documents:,}", f"{s.sentences:,}", f"{s.tokens:,}",
          f"{s.instances:,}", f"{s.multi_gold:,}", f"{s.word_types:,}",
          f"{s.sense_types:,}", f"{s.ambiguity:.2f}"] for s in all_stats],
    ))
    print("\n## Instances and ambiguity by PoS\n")
    print(table(
        ["Dataset"] + [f"{pos} (amb.)" for pos in POS_TAGS],
        [[s.name] + [
            f"{s.instances_by_pos[pos]:,} ({s.ambiguity_by_pos[pos]:.2f})"
            if s.instances_by_pos[pos] else "0" for pos in POS_TAGS
        ] for s in all_stats],
    ))
    print("\n## Instances by number of candidates\n")
    print(table(
        ["Dataset"] + [label for label, _, _ in POLYSEMY_BINS] + ["Max"],
        [[s.name] + [percent(s.polysemy_bins[label], s.instances)
                     for label, _, _ in POLYSEMY_BINS] + [str(s.max_candidates)]
         for s in all_stats],
    ))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-semcor", action="store_true", help="skip SemCor (slower)")
    args = parser.parse_args()

    wordnet = load_wordnet()
    all_stats = [
        compute_stats(name, load_corpus(xml), load_gold(gold), wordnet)
        for name, xml, gold in dataset_paths(include_semcor=not args.no_semcor)
    ]
    print_tables(all_stats)


if __name__ == "__main__":
    main()
