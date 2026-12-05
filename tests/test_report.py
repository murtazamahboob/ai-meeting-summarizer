from meetingsum.extract import (
    extract_actions,
    extract_decisions,
    extract_questions,
)
from meetingsum.report import follow_up_email, minutes_markdown
from meetingsum.segment import split_segments
from meetingsum.summarize import summarize
from meetingsum.transcript import parse_transcript

TEXT = """Ayesha: We decided to launch on the 15th of December.
Bilal: Bilal will fix the retry bug by Friday.
Sara: Should we offer refunds?
"""


def _parts():
    meeting = parse_transcript(TEXT, title="Launch Sync",
                               date="2026-12-01")
    return (
        meeting,
        summarize(meeting),
        extract_decisions(meeting),
        extract_actions(meeting),
        extract_questions(meeting),
        split_segments(meeting),
    )


def test_minutes_has_all_sections_and_tables():
    meeting, summary, decisions, actions, questions, segments = _parts()
    text = minutes_markdown(meeting, summary, decisions, actions,
                            questions, segments)
    assert text.startswith("# Minutes: Launch Sync")
    assert "**Date:** 2026-12-01" in text
    assert "**Attendees:** Ayesha, Bilal, Sara" in text
    for heading in ("## Summary", "## Decisions", "## Action items",
                    "## Open questions", "## Discussion by topic"):
        assert heading in text
    assert "| Bilal |" in text
    assert "2026-12-04" in text
    assert "15th of December" in text


def test_minutes_empty_sections_say_none_recorded():
    meeting = parse_transcript("Ayesha: Hello.\n", title="Chat")
    text = minutes_markdown(meeting, [], [], [], [], split_segments(meeting))
    assert text.count("None recorded.") == 3


def test_email_subject_decisions_and_actions():
    meeting, _, decisions, actions, _, _ = _parts()
    email = follow_up_email(meeting, decisions, actions)
    assert email.startswith("Subject: Minutes & next steps: Launch Sync")
    assert "15th of December" in email
    assert "Bilal: Bilal will fix the retry bug by Friday. by 2026-12-04" in email
    assert "looks wrong" in email


def test_email_without_items_still_reads_cleanly():
    meeting = parse_transcript("Ayesha: Hello.\n", title="Chat")
    email = follow_up_email(meeting, [], [])
    assert "Subject: Minutes & next steps: Chat" in email
    assert "Decisions:" not in email
