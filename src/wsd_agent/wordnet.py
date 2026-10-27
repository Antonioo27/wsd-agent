"""WordNet 3.0 access through NLTK: the candidate senses of a (lemma, PoS).

The WordNet data live in data/nltk_data/ (see docs/DATA_NOTES.md, section 12).

A synset is one meaning, written as the set of words that express it, e.g.
car.n.01 = {car, auto, automobile, machine, motorcar}. A sense key identifies
one word inside one synset (car%1:06:00::). The candidates of a lemma are the
synsets that contain it, each with the sense key of that lemma in it.
"""

import warnings
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import nltk
from nltk.corpus.reader.wordnet import WordNetCorpusReader

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "nltk_data"

# Universal PoS tags of the datasets -> WordNet PoS. NLTK's "a" also returns
# adjective satellites ("s"), whose sense keys contain %5.
UPOS_TO_WN = {"NOUN": "n", "VERB": "v", "ADJ": "a", "ADV": "r"}


@dataclass(frozen=True)
class Candidate:
    """One possible sense of a lemma."""

    key: str  # sense key of the lemma in this synset, e.g. "report%2:32:04::"
    synset: str  # NLTK synset name, e.g. "report.v.02"
    sense_number: int  # rank in WordNet's sense order; 1 = WordNet first sense
    definition: str
    examples: tuple[str, ...]
    lemma_names: tuple[str, ...]  # all words of the synset (synonyms)


def use_nltk_data(data_dir: str | Path = DEFAULT_DATA_DIR) -> None:
    """Make NLTK look for its data in data_dir first.

    NLTK only reads from folders listed in nltk.data.path.
    """
    data_dir = str(Path(data_dir).resolve())
    if data_dir not in nltk.data.path:
        nltk.data.path.insert(0, data_dir)


@lru_cache(maxsize=None)
def load_wordnet(data_dir: str | Path = DEFAULT_DATA_DIR) -> WordNetCorpusReader:
    """Open WordNet from data_dir (the folder passed to nltk.download)."""
    use_nltk_data(data_dir)
    root = nltk.data.find("corpora/wordnet.zip/wordnet/")
    with warnings.catch_warnings():
        # Without the multilingual data NLTK warns at load time; we only use English.
        warnings.filterwarnings("ignore", message="The multilingual functions")
        return WordNetCorpusReader(root, None)


def candidates(wordnet: WordNetCorpusReader, lemma: str, pos: str) -> list[Candidate]:
    """Candidate senses of (lemma, pos), in WordNet's sense order.

    pos is a Universal PoS tag as in the datasets (NOUN, VERB, ADJ, ADV).

    wordnet.lemmas() alone is not enough. It can return the same sense key twice
    (abcs and its reduced form abc lead to the same synset) and two keys for one
    synset that contains the word with and without a capital (Earth, earth).
    Keeping one candidate per synset, with the first word of the synset that
    matches the lemma, reproduces the official candidatesWN30.txt for all
    155,287 (lemma, PoS) pairs (docs/DECISIONS.md, D-007).
    """
    if pos not in UPOS_TO_WN:
        raise ValueError(f"unsupported PoS {pos!r}; expected one of {list(UPOS_TO_WN)}")
    lemma = lemma.lower()
    result: list[Candidate] = []
    seen = set()
    # synsets() also tries reduced forms of the lemma (morphy), so it can return
    # synsets that do not contain the lemma itself: those are skipped below.
    for synset in wordnet.synsets(lemma, UPOS_TO_WN[pos]):
        if synset in seen:
            continue
        seen.add(synset)
        match = next((x for x in synset.lemmas() if x.name().lower() == lemma), None)
        if match is None:
            continue
        result.append(
            Candidate(
                key=match.key(),
                synset=synset.name(),
                sense_number=len(result) + 1,
                definition=synset.definition(),
                examples=tuple(synset.examples()),
                lemma_names=tuple(synset.lemma_names()),
            )
        )
    return result
