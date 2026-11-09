"""Write system predictions in the scorer's format and score them.

A prediction file has the same format as the gold standard, one line per
answered instance, fields separated by a single space:

    d000.s000.t002 report%2:32:04::

Instances the system does not answer are simply left out (they lower recall).
Scores always come from the official Scorer.java of the framework.

Each run is saved in its own folder (docs/DECISIONS.md, D-009):

    results/<date>_<time>_<system>_<dataset>/
        predictions.key   the system's answers
        score.txt         the scorer's output, unchanged
        config.json       system, dataset, parameters, versions, date
"""

import json
import platform
import re
import subprocess
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCORER_SOURCE = REPO_ROOT / "data/WSD_Evaluation_Framework/Evaluation_Datasets/Scorer.java"
SCORER_BUILD_DIR = REPO_ROOT / "build/scorer"
RESULTS_DIR = REPO_ROOT / "results"


@dataclass(frozen=True)
class Score:
    """Percentages as printed by Scorer.java (one decimal digit)."""

    precision: float
    recall: float
    f1: float


@dataclass(frozen=True)
class RunResult:
    run_dir: Path
    score: Score


def write_predictions(predictions: Mapping[str, str], path: str | Path) -> None:
    """Write {instance_id: sense_key} to path, one "id key" line per instance.

    A dict cannot hold the same id twice, so duplicates are excluded by type.
    Empty values or values containing whitespace are rejected: Scorer.java
    splits lines on single spaces and would silently misread them.
    """
    lines = []
    for instance_id, sense_key in predictions.items():
        for value in (instance_id, sense_key):
            if not value or any(c.isspace() for c in value):
                raise ValueError(
                    f"invalid prediction {instance_id!r} -> {sense_key!r}: "
                    "ids and sense keys must be non-empty and contain no whitespace"
                )
        lines.append(f"{instance_id} {sense_key}\n")
    Path(path).write_text("".join(lines), encoding="utf-8")


_SCORE_LINE = re.compile(r"^(P|R|F1)=\s*(\S+)%$")


def parse_scorer_output(output: str) -> Score:
    """Read P, R and F1 from the output of Scorer.java.

    Any other line (e.g. "line number 3 not complete") or a NaN value means
    the prediction file was misread, so it is treated as an error.
    """
    values = {}
    for line in output.strip().splitlines():
        match = _SCORE_LINE.match(line.strip())
        if match is None:
            raise ValueError(f"unexpected scorer output line: {line!r}")
        name, value = match.groups()
        if value == "NaN":
            raise ValueError(f"scorer returned NaN for {name}: no answer was read")
        values[name] = float(value)
    if set(values) != {"P", "R", "F1"}:
        raise ValueError(f"incomplete scorer output: {output!r}")
    return Score(precision=values["P"], recall=values["R"], f1=values["F1"])


def java_version() -> str:
    """Version string of the `java` runtime, e.g. "21.0.12.1"."""
    output = subprocess.run(
        ["java", "-version"], capture_output=True, text=True, check=True
    ).stderr
    match = re.search(r'version "([^"]+)"', output)
    if match is None:
        raise RuntimeError(f"cannot read the Java version from: {output!r}")
    return match.group(1)


def _java_release(java: str) -> int:
    """Major release of a Java version string ("21.0.12.1" -> 21, "1.8.0" -> 8)."""
    parts = java.split(".")
    return int(parts[1]) if parts[0] == "1" else int(parts[0])


def compile_scorer(
    source: Path = SCORER_SOURCE, build_dir: Path = SCORER_BUILD_DIR
) -> Path:
    """Compile Scorer.java into build_dir if needed; return build_dir.

    It is compiled with --release equal to the `java` runtime's version: on
    this machine javac is newer (25) than java (21), and a class compiled for
    25 does not run on 21 (docs/DATA_NOTES.md, section 8).
    """
    compiled = build_dir / "Scorer.class"
    if compiled.exists() and compiled.stat().st_mtime >= source.stat().st_mtime:
        return build_dir
    build_dir.mkdir(parents=True, exist_ok=True)
    release = str(_java_release(java_version()))
    subprocess.run(
        ["javac", "--release", release, "-d", str(build_dir), str(source)],
        check=True,
    )
    return build_dir


def run_scorer(gold_path: str | Path, predictions_path: str | Path) -> tuple[Score, str]:
    """Score a prediction file with the official scorer; return (score, raw output)."""
    build_dir = compile_scorer()
    output = subprocess.run(
        ["java", "-cp", str(build_dir), "Scorer", str(gold_path), str(predictions_path)],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return parse_scorer_output(output), output


def git_state() -> dict[str, str | bool | None]:
    """Current commit and whether the working tree has uncommitted changes."""
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT,
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        dirty = bool(subprocess.run(
            ["git", "status", "--porcelain"], cwd=REPO_ROOT,
            capture_output=True, text=True, check=True,
        ).stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        return {"git_commit": None, "git_dirty": None}
    return {"git_commit": commit, "git_dirty": dirty}


def save_run(
    system: str,
    dataset: str,
    predictions: Mapping[str, str],
    gold_path: str | Path,
    params: Mapping[str, object] | None = None,
    results_dir: str | Path = RESULTS_DIR,
) -> RunResult:
    """Write predictions, score them and record the run in its own folder.

    system and dataset are short names used in the folder name; params holds
    the system's settings (empty for systems without parameters).
    """
    created_at = datetime.now().astimezone()
    run_dir = Path(results_dir) / f"{created_at:%Y-%m-%d_%H%M%S}_{system}_{dataset}"
    run_dir.mkdir(parents=True, exist_ok=False)

    predictions_path = run_dir / "predictions.key"
    write_predictions(predictions, predictions_path)
    score, scorer_output = run_scorer(gold_path, predictions_path)
    (run_dir / "score.txt").write_text(scorer_output, encoding="utf-8")

    config = {
        "system": system,
        "dataset": dataset,
        "params": dict(params or {}),
        "gold_path": str(Path(gold_path).resolve().relative_to(REPO_ROOT, walk_up=True)),
        "answered_instances": len(predictions),
        "score": asdict(score),
        "created_at": created_at.isoformat(timespec="seconds"),
        "versions": {
            "python": platform.python_version(),
            "wsd_agent": version("wsd-agent"),
            "nltk": version("nltk"),
            "java": java_version(),
            **git_state(),
        },
    }
    (run_dir / "config.json").write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return RunResult(run_dir=run_dir, score=score)


def latest_run(system: str, dataset: str, results_dir: str | Path = RESULTS_DIR) -> dict:
    """config.json of the most recent run of system on dataset, plus its folder.

    The folder is under "run_dir". Only runs whose config.json names exactly
    this system and dataset count (the folder of "a_x" on "y" also ends in "_x_y").
    """
    found = None
    # Folder names start with the date and time, so sorting them sorts the runs.
    for run_dir in sorted(Path(results_dir).glob(f"*_{system}_{dataset}")):
        config = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
        if config["system"] == system and config["dataset"] == dataset:
            found = {**config, "run_dir": run_dir}
    if found is None:
        raise FileNotFoundError(f"no run of {system} on {dataset} in {results_dir}")
    return found
