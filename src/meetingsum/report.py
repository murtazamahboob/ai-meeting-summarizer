"""Render minutes (Markdown) and a follow-up email draft from the
extracted items. Rendering is pure formatting — no new claims are
added beyond what extraction found.
"""

from __future__ import annotations

from .extract import ActionItem, Decision, OpenQuestion
from .segment import Segment
from .transcript import Meeting


def minutes_markdown(
    meeting: Meeting,
    summary: list[str],
    decisions: list[Decision],
    actions: list[ActionItem],
    questions: list[OpenQuestion],
    segments: list[Segment],
) -> str:
    lines = [f"# Minutes: {meeting.title}", ""]
    if meeting.date:
        lines.append(f"**Date:** {meeting.date}")
    lines.append(f"**Attendees:** {', '.join(meeting.speakers)}")
    duration = meeting.duration_seconds
    if duration is not None:
        lines.append(f"**Duration:** {duration // 60} min {duration % 60:02d} s")
    lines.append(f"**Words:** {meeting.word_count}")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    for sentence in summary:
        lines.append(f"- {sentence}")
    lines.append("")
    lines.append("## Decisions")
    lines.append("")
    if decisions:
        for decision in decisions:
            lines.append(f"- {decision.text} *({decision.speaker})*")
    else:
        lines.append("- None recorded.")
    lines.append("")
    lines.append("## Action items")
    lines.append("")
    if actions:
        lines.append("| Owner | Task | Due |")
        lines.append("|---|---|---|")
        for action in actions:
            due = action.due.isoformat() if action.due else "—"
            lines.append(f"| {action.owner} | {action.task} | {due} |")
    else:
        lines.append("None recorded.")
    lines.append("")
    lines.append("## Open questions")
    lines.append("")
    if questions:
        for question in questions:
            lines.append(f"- {question.text} *({question.speaker})*")
    else:
        lines.append("- None recorded.")
    lines.append("")
    lines.append("## Discussion by topic")
    lines.append("")
    for segment in segments:
        lines.append(f"### {segment.title}")
        lines.append("")
        lines.append(f"_{len(segment.utterances)} utterances, "
                     f"{segment.words} words, "
                     f"speakers: {', '.join(segment.speakers)}_")
        lines.append("")
    return "\n".join(lines)


def follow_up_email(
    meeting: Meeting,
    decisions: list[Decision],
    actions: list[ActionItem],
) -> str:
    lines = [f"Subject: Minutes & next steps: {meeting.title}", ""]
    lines.append("Hi all,")
    lines.append("")
    lines.append(f"Thanks for the {meeting.title.lower()} "
                 f"on {meeting.date or 'today'}. Here's what we agreed:")
    lines.append("")
    if decisions:
        lines.append("Decisions:")
        for decision in decisions:
            lines.append(f"- {decision.text}")
        lines.append("")
    if actions:
        lines.append("Next steps:")
        for action in actions:
            due = f" by {action.due.isoformat()}" if action.due else ""
            lines.append(f"- {action.owner}: {action.task}{due}")
        lines.append("")
    lines.append("Please reply if anything above looks wrong — "
                 "otherwise I'll take the minutes as agreed.")
    lines.append("")
    lines.append("Thanks,")
    return "\n".join(lines)
