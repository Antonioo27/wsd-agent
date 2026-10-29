"""LLM baseline with a direct prompt: no tools, one call per instance.

The prompt gives the sentence with the target word in [brackets] and the
numbered WordNet candidates (definition and examples), in WordNet's sense
order, and asks for the number of the sense only. Example (dev set):

    Which sense of the target word, marked with [brackets], is used in the sentence?
    Sentence: ... research by us and six of our colleagues that was [reported] in ...
    Target word: report (verb)
    Senses:
    1. to give an account or representation of in words Examples: "Discreet ..."
    2. announce as the result of an investigation or experience or finding ...
    ...
    Answer with the number of the sense only.

Choices (docs/DECISIONS.md, D-016):
- instances with a single candidate are answered without calling the LLM;
- an answer that is not a sense number, or a number out of range, gives no
  answer for the instance (no fallback): the score measures the LLM alone.
"""

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from nltk.corpus.reader.wordnet import WordNetCorpusReader

from wsd_agent.corpus import Instance
from wsd_agent.llm import LLM, LLMReply
from wsd_agent.wordnet import Candidate, candidates

POS_NAMES = {"NOUN": "noun", "VERB": "verb", "ADJ": "adjective", "ADV": "adverb"}

# "5", " 5\n", "5.", "Sense 5": the whole answer must be one sense number.
_ANSWER = re.compile(r"\s*(?:sense\s*)?(\d+)\.?\s*", re.IGNORECASE)


@dataclass(frozen=True)
class Outcome:
    """What happened to one instance, for the analysis of a run."""

    instance_id: str
    n_senses: int
    status: str  # "llm", "invalid" (unreadable answer), "failed" (no reply), "monosemous", "no-candidates"
    sense_number: int | None = None
    key: str | None = None
    reply: LLMReply | None = None


def build_prompt(instance: Instance, senses: list[Candidate]) -> str:
    tokens = [token.text for token in instance.sentence.tokens]
    tokens[instance.index] = f"[{tokens[instance.index]}]"
    lines = [
        "Which sense of the target word, marked with [brackets], is used in the sentence?",
        f"Sentence: {' '.join(tokens)}",
        f"Target word: {instance.lemma} ({POS_NAMES[instance.pos]})",
        "Senses:",
    ]
    for sense in senses:
        examples = "; ".join(f'"{e}"' for e in sense.examples)
        lines.append(
            f"{sense.sense_number}. {sense.definition}"
            + (f" Examples: {examples}" if examples else "")
        )
    lines.append("Answer with the number of the sense only.")
    return "\n".join(lines)


def parse_answer(text: str | None, n_senses: int) -> int | None:
    """The sense number in the answer, or None if it is unreadable or out of range."""
    match = _ANSWER.fullmatch(text or "")
    if not match:
        return None
    number = int(match.group(1))
    return number if 1 <= number <= n_senses else None


class DirectPrompt:
    def __init__(self, llm: LLM, wordnet: WordNetCorpusReader):
        self.llm = llm
        self.wordnet = wordnet

    def predict(
        self,
        instances: Iterable[Instance],
        workers: int = 1,
        on_reply: Callable[[int, LLMReply], None] | None = None,
    ) -> tuple[dict[str, str], list[Outcome]]:
        """Answer every instance; returns {instance_id: sense_key} and one Outcome each.

        Only polysemous instances reach the LLM; on_reply(index, reply) is
        called with their index among those calls.
        """
        outcomes: dict[str, Outcome] = {}
        queries = []  # (instance, senses) sent to the LLM
        order = []
        for instance in instances:
            order.append(instance.id)
            senses = candidates(self.wordnet, instance.lemma, instance.pos)
            if not senses:
                outcomes[instance.id] = Outcome(instance.id, 0, "no-candidates")
            elif len(senses) == 1:
                outcomes[instance.id] = Outcome(
                    instance.id, 1, "monosemous", 1, senses[0].key
                )
            else:
                queries.append((instance, senses))

        prompts = [build_prompt(instance, senses) for instance, senses in queries]
        replies = self.llm.generate_many(prompts, workers=workers, on_reply=on_reply)
        for (instance, senses), reply in zip(queries, replies):
            outcomes[instance.id] = _outcome(instance, senses, reply)

        ordered = [outcomes[instance_id] for instance_id in order]
        predictions = {o.instance_id: o.key for o in ordered if o.key is not None}
        return predictions, ordered


def _outcome(instance: Instance, senses: list[Candidate], reply: LLMReply) -> Outcome:
    if reply.text is None:
        return Outcome(instance.id, len(senses), "failed", reply=reply)
    number = parse_answer(reply.text, len(senses))
    if number is None:
        return Outcome(instance.id, len(senses), "invalid", reply=reply)
    return Outcome(
        instance.id, len(senses), "llm", number, senses[number - 1].key, reply
    )
