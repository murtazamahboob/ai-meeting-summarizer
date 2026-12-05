from meetingsum.summarize import score_sentence, summarize, tldr
from meetingsum.transcript import parse_transcript

TEXT = """Ayesha: Welcome to the launch sync.
Ayesha: We decided to launch on the 15th of December at $29 per month.
Bilal: The build is ready and the tests are green.
Sara: Should we offer refunds on the annual plan?
Omar: The launch email goes out on launch morning.
Ayesha: One important thing: the retry fix is a blocker for launch.
"""


def _meeting():
    return parse_transcript(TEXT)


def test_summary_is_short_in_order_and_from_the_meeting():
    meeting = _meeting()
    summary = summarize(meeting, max_sentences=3)
    assert len(summary) == 3
    sentences = [s for _, _, s in meeting.sentences()]
    assert all(s in sentences for s in summary)
    assert sentences.index(summary[0]) < sentences.index(summary[1])


def test_summary_prefers_decisions_over_questions():
    summary = summarize(_meeting(), max_sentences=2)
    assert any("decided" in s for s in summary)
    assert not any(s.endswith("?") for s in summary)


def test_tldr_is_the_top_sentence():
    meeting = _meeting()
    assert tldr(meeting) == summarize(meeting, max_sentences=1)[0]
    assert "decided" in tldr(meeting)


def test_tldr_empty_meeting_is_empty():
    assert tldr(parse_transcript("")) == ""


def test_score_sentence_decision_boost_and_question_penalty():
    assert score_sentence("We decided to launch on Monday.", False, False) > \
        score_sentence("Should we launch on Monday?", False, False)
    assert score_sentence("Hi.", False, False) < \
        score_sentence("The launch is on Monday.", False, False)


def test_score_sentence_first_sentence_bonus():
    assert score_sentence("The launch is on Monday.", True, False) > \
        score_sentence("The launch is on Monday.", False, False)


def test_score_sentence_number_bonus():
    assert score_sentence("We launch at $29 per month.", False, False) > \
        score_sentence("We launch per month.", False, False)
