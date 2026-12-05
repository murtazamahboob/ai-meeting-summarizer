"""Extract decisions, action items, open questions and key points.

All extraction is rule-based and explainable: every item keeps the
sentence it came from, who said it and which utterance it was in.
Nothing is guessed — a sentence is only a decision, an action or a
question when it matches an explicit cue. Action owners come from
``@Name`` mentions, ``Name will/to/should`` phrasing, or ``I'll``
(the speaker). Due dates are resolved with :func:`dates.resolve_due`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from .dates import resolve_due
from .transcript import Meeting, split_sentences

_DECISION_RE = re.compile(
    r"\b(decided|we'?ve decided|we decided|agreed (?:to|that|on)|"
    r"going with|let'?s go with|we'?ll go with|decision:|final call|"
    r"settled on|confirmed (?:that|we))\b",
    re.IGNORECASE,
)
_ACTION_PREFIX_RE = re.compile(
    r"^(?:action|todo|ai|follow[- ]?up)\s*[:\-]\s*", re.IGNORECASE)
_OWNER_WILL_RE = re.compile(
    r"\b([A-Z][a-z]+)\s+(?:will|to|should|needs to|is going to|must)\b")
_MENTION_RE = re.compile(r"@([A-Z][a-z]+)\b")
_ILL_RE = re.compile(r"^\s*(?:I'?ll|I will)\b", re.IGNORECASE)
_DUE_RE = re.compile(
    r"\bby\s+([A-Za-z]+\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?|"
    r"\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+(?:\s+\d{4})?|"
    r"next\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
    r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
    r"tomorrow|today|end of week|next week|in\s+\d+\s+(?:days?|weeks?)|"
    r"\d{4}-\d{2}-\d{2})\b",
    re.IGNORECASE,
)
_QUESTION_START_RE = re.compile(
    r"^(what about|do we|should we|can we|could we|how do we|"
    r"what if|who(?:'s| is)|when (?:do|will|should))",
    re.IGNORECASE,
)
_KEY_RE = re.compile(
    r"\b(important|key point|remember|note that|bottom line|"
    r"main thing|critical|blocker|risk)\b",
    re.IGNORECASE,
)
_VERB_PHRASES = ("will", "to", "should", "needs to", "is going to", "must")


@dataclass
class Decision:
    text: str
    speaker: str
    utterance_index: int


@dataclass
class ActionItem:
    owner: str
    task: str
    due: date | None
    due_text: str | None
    speaker: str
    utterance_index: int


@dataclass
class OpenQuestion:
    text: str
    speaker: str
    utterance_index: int


def extract_decisions(meeting: Meeting) -> list[Decision]:
    out: list[Decision] = []
    for index, speaker, sentence in meeting.sentences():
        if _DECISION_RE.search(sentence):
            out.append(Decision(text=sentence.strip(), speaker=speaker,
                                utterance_index=index))
    return out


def _owner_of(sentence: str, speaker: str) -> str | None:
    mention = _MENTION_RE.search(sentence)
    if mention:
        return mention.group(1)
    will = _OWNER_WILL_RE.search(sentence)
    if will:
        return will.group(1)
    if _ILL_RE.search(sentence):
        return speaker
    return None


def _clean_task(sentence: str) -> str:
    task = _ACTION_PREFIX_RE.sub("", sentence).strip()
    task = _MENTION_RE.sub("", task).strip()
    task = re.sub(r"\s+", " ", task)
    return task


def extract_actions(meeting: Meeting) -> list[ActionItem]:
    meeting_date = _meeting_date(meeting)
    out: list[ActionItem] = []
    for index, speaker, sentence in meeting.sentences():
        owner = _owner_of(sentence, speaker)
        explicit = bool(_ACTION_PREFIX_RE.match(sentence))
        if owner is None and not explicit:
            continue
        due_text = None
        due = None
        due_match = _DUE_RE.search(sentence)
        if due_match and meeting_date is not None:
            due_text = due_match.group(1)
            due = resolve_due(due_text, meeting_date)
        task = _clean_task(sentence)
        if explicit and owner is None:
            owner = speaker
        out.append(ActionItem(
            owner=owner or speaker,
            task=task,
            due=due,
            due_text=due_text,
            speaker=speaker,
            utterance_index=index,
        ))
    return out


def extract_questions(meeting: Meeting) -> list[OpenQuestion]:
    out: list[OpenQuestion] = []
    for index, speaker, sentence in meeting.sentences():
        if sentence.rstrip().endswith("?") or _QUESTION_START_RE.search(sentence):
            out.append(OpenQuestion(text=sentence.strip(), speaker=speaker,
                                    utterance_index=index))
    return out


def key_points(meeting: Meeting) -> list[str]:
    """Sentences carrying a key-point cue, in meeting order, deduped."""
    seen: set[str] = set()
    out: list[str] = []
    for _, _, sentence in meeting.sentences():
        if _KEY_RE.search(sentence) and sentence not in seen:
            seen.add(sentence)
            out.append(sentence.strip())
    return out


def _meeting_date(meeting: Meeting) -> date | None:
    if not meeting.date:
        return None
    try:
        year, month, day = (int(part) for part in meeting.date.split("-"))
        return date(year, month, day)
    except ValueError:
        return None
