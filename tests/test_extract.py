from meetingsum.extract import (
    extract_actions,
    extract_decisions,
    extract_questions,
    key_points,
)
from meetingsum.transcript import parse_transcript

TEXT = """Ayesha: We decided to launch on the 15th of December.
Bilal: Agreed, the retry fix is a blocker for launch.
Ayesha: Bilal will fix the payment retry bug by Friday.
Sara: I will finish the onboarding screens by Wednesday.
Omar: Action: Omar to send the press list to Ayesha by tomorrow.
Ayesha: @Sara please review the pricing page by Thursday.
Sara: Should we offer a refund policy for the annual plan?
Omar: Do we localise for Spanish at launch?
Bilal: One important thing: the checkout needs a load test.
Ayesha: The weather is nice today.
"""


def _meeting():
    return parse_transcript(TEXT, date="2026-12-01")


def test_decisions_only_match_cues():
    decisions = extract_decisions(_meeting())
    assert len(decisions) == 1
    assert decisions[0].speaker == "Ayesha"
    assert "15th of December" in decisions[0].text
    assert decisions[0].utterance_index == 0


def test_agreed_without_object_is_not_a_decision():
    decisions = extract_decisions(_meeting())
    assert all("blocker" not in d.text for d in decisions)


def test_actions_find_owners_and_dues():
    actions = extract_actions(_meeting())
    by_owner: dict[str, list] = {}
    for action in actions:
        by_owner.setdefault(action.owner, []).append(action)
    assert set(by_owner) == {"Bilal", "Sara", "Omar"}
    assert by_owner["Bilal"][0].due.isoformat() == "2026-12-04"
    assert sorted(a.due.isoformat() for a in by_owner["Sara"]) == [
        "2026-12-02", "2026-12-03"]
    assert by_owner["Omar"][0].due.isoformat() == "2026-12-02"
    assert "retry bug" in by_owner["Bilal"][0].task
    assert "onboarding" in by_owner["Sara"][0].task


def test_action_prefix_uses_speaker_when_no_owner():
    meeting = parse_transcript(
        "Ayesha: Action: book the launch review by Monday.\n",
        date="2026-12-01")
    actions = extract_actions(meeting)
    assert len(actions) == 1
    assert actions[0].owner == "Ayesha"
    assert actions[0].due.isoformat() == "2026-12-07"
    assert actions[0].task.startswith("book the launch review")


def test_mention_owner_and_task_cleaned():
    actions = extract_actions(_meeting())
    mentioned = [a for a in actions
                 if a.owner == "Sara" and "pricing page" in a.task]
    assert len(mentioned) == 1
    assert "@Sara" not in mentioned[0].task
    assert mentioned[0].due.isoformat() == "2026-12-03"


def test_actions_without_due_date_keep_none():
    meeting = parse_transcript("Ayesha: Bilal will review the notes.\n",
                               date="2026-12-01")
    actions = extract_actions(meeting)
    assert len(actions) == 1
    assert actions[0].due is None
    assert actions[0].due_text is None


def test_actions_without_meeting_date_keep_none():
    meeting = parse_transcript("Ayesha: Bilal will review by Friday.\n")
    actions = extract_actions(meeting)
    assert actions[0].due is None


def test_questions_by_punctuation_and_by_starter():
    questions = extract_questions(_meeting())
    assert len(questions) == 2
    assert questions[0].speaker == "Sara"
    assert "refund policy" in questions[0].text


def test_key_points_dedupe_and_cues():
    points = key_points(_meeting())
    assert len(points) == 2
    assert any("blocker" in p for p in points)
    assert any("important thing" in p for p in points)
    assert all("weather" not in p for p in points)
