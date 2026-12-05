"""Extractive summary: score every sentence, keep the best, in order.

Scoring is transparent and deterministic:
- +3 for a decision cue word (decided, agreed, going with, decision)
- +1 for a topic word (launch, deadline, price, ...), +2 for a key-point cue
- +2 for the first sentence of a segment, +1 for the last
- +1 for a sentence that names a number, date or money amount
- -1 for a question, -2 for a sentence under 4 words
- length penalty outside 8-28 words (keeps the summary readable)

The summary never invents text: it only reorders sentences that were
actually said.
"""

from __future__ import annotations

import re

from .segment import split_segments
from .transcript import Meeting, split_sentences

_DECISION_WORDS = re.compile(
    r"\b(decided|agreed|going with|decision|settled on|confirmed)\b",
    re.IGNORECASE,
)
_TOPIC_WORDS = re.compile(
    r"\b(launch|deadline|ship|release|budget|price|pricing)\b",
    re.IGNORECASE,
)
_KEY_WORDS = re.compile(
    r"\b(important|key|remember|note that|bottom line|blocker|risk|"
    r"critical|must|need to)\b",
    re.IGNORECASE,
)
_NUMBER_RE = re.compile(r"\d+|[$€£]\s?\d+|\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b")


def score_sentence(sentence: str, is_first: bool, is_last: bool) -> int:
    score = 0
    if _DECISION_WORDS.search(sentence):
        score += 3
    if _TOPIC_WORDS.search(sentence):
        score += 1
    if _KEY_WORDS.search(sentence):
        score += 2
    if is_first:
        score += 2
    if is_last:
        score += 1
    if _NUMBER_RE.search(sentence):
        score += 1
    if sentence.rstrip().endswith("?"):
        score -= 1
    words = len(sentence.split())
    if words < 4:
        score -= 2
    elif words > 28:
        score -= 1
    return score


def summarize(meeting: Meeting, max_sentences: int = 8) -> list[str]:
    """Top-scoring sentences, returned in the order they were said."""
    segments = split_segments(meeting)
    firsts: set[int] = set()
    lasts: set[int] = set()
    for segment in segments:
        if segment.utterances:
            firsts.add(segment.utterances[0].index)
            lasts.add(segment.utterances[-1].index)
    scored: list[tuple[int, int, str]] = []
    for index, speaker, sentence in meeting.sentences():
        utterance = meeting.utterances[index]
        utterance_sentences = split_sentences(utterance.text)
        is_first = index in firsts and sentence == utterance_sentences[0]
        is_last = index in lasts and sentence == utterance_sentences[-1]
        scored.append((score_sentence(sentence, is_first, is_last),
                       index, sentence))
    scored.sort(key=lambda item: (-item[0], item[1]))
    chosen = sorted(scored[:max_sentences], key=lambda item: item[1])
    return [sentence for _, _, sentence in chosen]


def tldr(meeting: Meeting) -> str:
    """The single highest-scoring sentence, or '' for an empty meeting."""
    summary = summarize(meeting, max_sentences=1)
    return summary[0] if summary else ""
