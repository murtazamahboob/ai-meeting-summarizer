"""AI Meeting Summarizer: transcript -> minutes, decisions, action items,
open questions and an extractive summary.

Offline, deterministic, standard library only. No model, no API key, no
real meetings: the bundled demo transcript is synthetic and fictional.
"""

from .dates import resolve_due
from .extract import (
    ActionItem,
    Decision,
    OpenQuestion,
    extract_actions,
    extract_decisions,
    extract_questions,
    key_points,
)
from .report import follow_up_email, minutes_markdown
from .segment import Segment, split_segments
from .summarize import summarize, tldr
from .transcript import Meeting, Utterance, load_transcript, parse_transcript

__all__ = [
    "ActionItem",
    "Decision",
    "Meeting",
    "OpenQuestion",
    "Segment",
    "Utterance",
    "extract_actions",
    "extract_decisions",
    "extract_questions",
    "follow_up_email",
    "key_points",
    "load_transcript",
    "minutes_markdown",
    "parse_transcript",
    "resolve_due",
    "split_segments",
    "summarize",
    "tldr",
]
