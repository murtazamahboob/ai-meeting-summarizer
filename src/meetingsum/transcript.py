"""Parse a plain-text meeting transcript into utterances.

Accepted line format (timestamp optional, speaker required)::

    00:04:12 Ayesha: Let's start with pricing.
    [00:04:12] Ayesha: Let's start with pricing.
    Ayesha: Let's start with pricing.

A line with no speaker is treated as a continuation of the previous
utterance. Blank lines are skipped. A line that cannot be parsed before
any utterance exists raises ``ValueError`` with the line number.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

_LINE_RE = re.compile(
    r"^(?:\[?(\d{1,2}:\d{2}(?::\d{2})?)\]?\s+)?"
    r"([A-Z][A-Za-z][A-Za-z .'-]{0,29}):\s+(.*\S)\s*$"
)
_TIME_RE = re.compile(r"^(\d{1,2}):(\d{2})(?::(\d{2}))?$")


def parse_time_to_seconds(text: str) -> int:
    """'MM:SS' or 'HH:MM:SS' -> seconds since the meeting started."""
    match = _TIME_RE.match(text.strip())
    if not match:
        raise ValueError(f"not a timestamp: {text!r}")
    first, second, third = match.groups()
    if third is None:
        return int(first) * 60 + int(second)
    return int(first) * 3600 + int(second) * 60 + int(third)


@dataclass(frozen=True)
class Utterance:
    speaker: str
    text: str
    start_seconds: int | None = None
    index: int = 0

    @property
    def words(self) -> int:
        return len(self.text.split())


@dataclass
class Meeting:
    title: str = "Meeting"
    date: str | None = None  # ISO date, e.g. "2026-12-01"
    utterances: list[Utterance] = field(default_factory=list)

    @property
    def speakers(self) -> list[str]:
        seen: list[str] = []
        for utterance in self.utterances:
            if utterance.speaker not in seen:
                seen.append(utterance.speaker)
        return seen

    @property
    def word_count(self) -> int:
        return sum(u.words for u in self.utterances)

    @property
    def duration_seconds(self) -> int | None:
        starts = [u.start_seconds for u in self.utterances
                  if u.start_seconds is not None]
        if len(starts) < 2:
            return None
        return max(starts) - min(starts)

    def speaker_stats(self) -> list[dict]:
        """Per-speaker counts in first-appearance order."""
        stats: dict[str, dict] = {}
        for utterance in self.utterances:
            entry = stats.setdefault(utterance.speaker,
                                     {"speaker": utterance.speaker,
                                      "utterances": 0, "words": 0})
            entry["utterances"] += 1
            entry["words"] += utterance.words
        total = max(self.word_count, 1)
        for entry in stats.values():
            entry["share"] = round(entry["words"] / total, 3)
        return list(stats.values())

    def sentences(self) -> list[tuple[int, str, str]]:
        """(utterance index, speaker, sentence) for every sentence."""
        out: list[tuple[int, str, str]] = []
        for utterance in self.utterances:
            for sentence in split_sentences(utterance.text):
                out.append((utterance.index, utterance.speaker, sentence))
        return out


def split_sentences(text: str) -> list[str]:
    """Split on sentence-ending punctuation, keeping the punctuation."""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def parse_transcript(text: str, title: str = "Meeting",
                     date: str | None = None) -> Meeting:
    utterances: list[Utterance] = []
    for line_no, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        match = _LINE_RE.match(line)
        if match:
            stamp, speaker, body = match.groups()
            utterances.append(Utterance(
                speaker=speaker.strip(),
                text=body.strip(),
                start_seconds=(parse_time_to_seconds(stamp)
                               if stamp else None),
                index=len(utterances),
            ))
        elif utterances:
            previous = utterances[-1]
            utterances[-1] = Utterance(
                speaker=previous.speaker,
                text=f"{previous.text} {line}",
                start_seconds=previous.start_seconds,
                index=previous.index,
            )
        else:
            raise ValueError(
                f"line {line_no}: cannot parse before any utterance: {raw!r}")
    return Meeting(title=title, date=date, utterances=utterances)


def load_transcript(path: str | Path, title: str = "Meeting",
                    date: str | None = None) -> Meeting:
    return parse_transcript(Path(path).read_text(encoding="utf-8"),
                            title=title, date=date)
