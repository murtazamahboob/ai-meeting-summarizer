"""CLI: ``meetingsum demo`` (bundled synthetic transcript),
``meetingsum summarize --transcript FILE [--date YYYY-MM-DD]``,
``meetingsum actions``, ``meetingsum decisions``, ``meetingsum report``,
``meetingsum email``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .extract import (
    extract_actions,
    extract_decisions,
    extract_questions,
)
from .report import follow_up_email, minutes_markdown
from .segment import split_segments
from .summarize import summarize, tldr
from .transcript import Meeting, load_transcript

DEMO_PATH = Path(__file__).resolve().parents[2] / "examples" / "demo_transcript.txt"


def _load(args) -> Meeting:
    path = Path(args.transcript) if args.transcript else DEMO_PATH
    title = args.title or path.stem.replace("_", " ").title()
    return load_transcript(path, title=title, date=args.date)


def _print_header(meeting: Meeting) -> None:
    print(f"{meeting.title} — {len(meeting.utterances)} utterances, "
          f"{meeting.word_count} words, speakers: {', '.join(meeting.speakers)}")


def cmd_demo(args) -> int:
    meeting = load_transcript(DEMO_PATH, title="Northwind Launch Sync",
                              date="2026-12-01")
    decisions = extract_decisions(meeting)
    actions = extract_actions(meeting)
    questions = extract_questions(meeting)
    segments = split_segments(meeting)
    summary = summarize(meeting)
    _print_header(meeting)
    print(f"Segments: {len(segments)} — "
          + ", ".join(segment.title for segment in segments))
    print(f"\nTL;DR: {tldr(meeting)}")
    print("\nSummary:")
    for sentence in summary:
        print(f"  - {sentence}")
    print(f"\nDecisions ({len(decisions)}):")
    for decision in decisions:
        print(f"  - {decision.text} ({decision.speaker})")
    print(f"\nAction items ({len(actions)}):")
    for action in actions:
        due = action.due.isoformat() if action.due else "no due date"
        print(f"  - {action.owner}: {action.task} [{due}]")
    print(f"\nOpen questions ({len(questions)}):")
    for question in questions:
        print(f"  - {question.text} ({question.speaker})")
    return 0


def cmd_summarize(args) -> int:
    meeting = _load(args)
    _print_header(meeting)
    for sentence in summarize(meeting, max_sentences=args.sentences):
        print(f"- {sentence}")
    return 0


def cmd_actions(args) -> int:
    meeting = _load(args)
    for action in extract_actions(meeting):
        due = action.due.isoformat() if action.due else "no due date"
        print(f"{action.owner}: {action.task} [{due}]")
    return 0


def cmd_decisions(args) -> int:
    meeting = _load(args)
    for decision in extract_decisions(meeting):
        print(f"{decision.speaker}: {decision.text}")
    return 0


def cmd_report(args) -> int:
    meeting = _load(args)
    print(minutes_markdown(
        meeting,
        summarize(meeting),
        extract_decisions(meeting),
        extract_actions(meeting),
        extract_questions(meeting),
        split_segments(meeting),
    ))
    return 0


def cmd_email(args) -> int:
    meeting = _load(args)
    print(follow_up_email(meeting, extract_decisions(meeting),
                          extract_actions(meeting)))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="meetingsum")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="run the bundled synthetic meeting")
    for name, help_text in [
        ("summarize", "print the extractive summary"),
        ("actions", "list action items with owners and due dates"),
        ("decisions", "list decisions"),
        ("report", "print full minutes in Markdown"),
        ("email", "print a follow-up email draft"),
    ]:
        child = sub.add_parser(name, help=help_text)
        child.add_argument("--transcript", default=None)
        child.add_argument("--date", default=None,
                           help="meeting date, YYYY-MM-DD")
        child.add_argument("--title", default=None)
        if name == "summarize":
            child.add_argument("--sentences", type=int, default=8)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    commands = {
        "demo": cmd_demo,
        "summarize": cmd_summarize,
        "actions": cmd_actions,
        "decisions": cmd_decisions,
        "report": cmd_report,
        "email": cmd_email,
    }
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
