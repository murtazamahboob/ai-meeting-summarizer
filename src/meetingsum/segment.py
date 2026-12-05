"""Split a meeting into topic segments.

A new segment starts when an utterance opens with an agenda cue
("next topic", "moving on", "let's talk about", ...) or when the
speaker changes after a long run of one speaker is not enough — only
explicit cues split, so segmentation is deterministic and explainable.
Segment titles come from the words after the cue.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .transcript import Meeting, Utterance

_CUE_RE = re.compile(
    r"\b(?:next topic|moving on|let'?s move (?:on|to)|next up|"
    r"now (?:on|to)|switching to|let'?s talk about|"
    r"on to|first up|lastly|finally,?)\b[:\s]*",
    re.IGNORECASE,
)
_STOPWORDS = {
    "the", "a", "an", "and", "of", "to", "our", "for", "on", "in", "we",
    "about", "with", "this", "that",
}


@dataclass
class Segment:
    index: int
    title: str
    utterances: list[Utterance]

    @property
    def speakers(self) -> list[str]:
        seen: list[str] = []
        for utterance in self.utterances:
            if utterance.speaker not in seen:
                seen.append(utterance.speaker)
        return seen

    @property
    def words(self) -> int:
        return sum(u.words for u in self.utterances)


def _title_from(text: str) -> str:
    cleaned = _CUE_RE.sub("", text, count=1).strip(" .:," )
    # Only the cue's own clause — stop at the first sentence boundary.
    cleaned = re.split(r"[.!?]", cleaned, maxsplit=1)[0]
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z-]*", cleaned)]
    meaningful = [w for w in words if w.lower() not in _STOPWORDS]
    picked = (meaningful or words)[:4]
    title = " ".join(picked).strip().title()
    return title or "Discussion"


def split_segments(meeting: Meeting) -> list[Segment]:
    segments: list[Segment] = []
    current: list[Utterance] = []
    current_title = "Opening"
    for utterance in meeting.utterances:
        if _CUE_RE.search(utterance.text) and current:
            segments.append(Segment(index=len(segments),
                                     title=current_title,
                                     utterances=current))
            current = [utterance]
            current_title = _title_from(utterance.text)
        else:
            if not current and _CUE_RE.search(utterance.text):
                current_title = _title_from(utterance.text)
            current.append(utterance)
    if current:
        segments.append(Segment(index=len(segments),
                                 title=current_title,
                                 utterances=current))
    return segments
