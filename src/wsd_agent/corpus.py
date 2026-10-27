"""Load the `.data.xml` files of the WSD Unified Evaluation Framework.

File structure (see docs/DATA_NOTES.md):

    <corpus lang="en" source="...">
      <text id="d000">
        <sentence id="d000.s000">
          <wf lemma="you" pos="PRON">Your</wf>
          <instance id="d000.s000.t000" lemma="refer" pos="VERB">referred</instance>
          ...

`wf` elements are context words; `instance` elements are the words to
disambiguate.
"""

import xml.etree.ElementTree as ET
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Token:
    """One word of a sentence, as written in the XML file."""

    text: str  # surface form; multiword expressions contain spaces ("pointed out")
    lemma: str  # multiword expressions use underscores ("point_out")
    pos: str  # Universal PoS tag (NOUN, VERB, ADJ, ADV, DET, ...)
    instance_id: str | None = None  # set only for words to disambiguate

    @property
    def is_instance(self) -> bool:
        return self.instance_id is not None


@dataclass(frozen=True)
class Sentence:
    id: str
    tokens: tuple[Token, ...]

    @property
    def text(self) -> str:
        return " ".join(token.text for token in self.tokens)


@dataclass(frozen=True)
class Document:
    id: str
    sentences: tuple[Sentence, ...]

    def instances(self) -> Iterator["Instance"]:
        for sentence in self.sentences:
            for index, token in enumerate(sentence.tokens):
                if token.instance_id is not None:
                    yield Instance(
                        id=token.instance_id,
                        lemma=token.lemma,
                        pos=token.pos,
                        text=token.text,
                        index=index,
                        sentence=sentence,
                    )


@dataclass(frozen=True)
class Instance:
    """A word to disambiguate, with a link to its sentence for the context."""

    id: str
    lemma: str
    pos: str
    text: str
    index: int  # position of the word in sentence.tokens
    sentence: Sentence = field(repr=False)


@dataclass(frozen=True)
class Corpus:
    source: str  # value of the `source` attribute of <corpus>
    documents: tuple[Document, ...]

    def sentences(self) -> Iterator[Sentence]:
        for document in self.documents:
            yield from document.sentences

    def instances(self) -> Iterator[Instance]:
        for document in self.documents:
            yield from document.instances()


def load_corpus(path: str | Path) -> Corpus:
    """Read a `.data.xml` file into a Corpus."""
    root = ET.parse(path).getroot()
    if root.tag != "corpus":
        raise ValueError(f"{path}: expected <corpus> as root, found <{root.tag}>")
    documents = tuple(_parse_document(text) for text in root.iter("text"))
    return Corpus(source=root.get("source", ""), documents=documents)


def _parse_document(element: ET.Element) -> Document:
    sentences = tuple(_parse_sentence(s) for s in element.iter("sentence"))
    return Document(id=element.get("id", ""), sentences=sentences)


def _parse_sentence(element: ET.Element) -> Sentence:
    tokens = tuple(_parse_token(child) for child in element)
    return Sentence(id=element.get("id", ""), tokens=tokens)


def _parse_token(element: ET.Element) -> Token:
    if element.tag not in ("wf", "instance"):
        raise ValueError(f"unexpected element <{element.tag}> inside a sentence")
    instance_id = element.get("id") if element.tag == "instance" else None
    if element.tag == "instance" and not instance_id:
        raise ValueError("<instance> element without an id")
    return Token(
        text=element.text or "",
        lemma=element.get("lemma", ""),
        pos=element.get("pos", ""),
        instance_id=instance_id,
    )
