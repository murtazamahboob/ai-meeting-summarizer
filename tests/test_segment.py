from meetingsum.segment import split_segments
from meetingsum.transcript import parse_transcript

TEXT = """00:00:00 Ayesha: Welcome to the launch sync.
00:01:00 Ayesha: First up, pricing. We need a price today.
00:02:00 Omar: The $29 tier tested best.
00:03:00 Ayesha: Next topic, the launch date. Marketing needs ten days.
00:04:00 Bilal: The build is ready on the 10th.
00:05:00 Ayesha: Moving on to the beta rollout. Two hundred users.
"""


def test_cues_split_into_segments_with_titles():
    segments = split_segments(parse_transcript(TEXT))
    assert [s.title for s in segments] == [
        "Opening", "Pricing", "Launch Date", "Beta Rollout"]
    assert [len(s.utterances) for s in segments] == [1, 2, 2, 1]


def test_segment_speakers_and_words():
    segments = split_segments(parse_transcript(TEXT))
    assert segments[1].speakers == ["Ayesha", "Omar"]
    assert segments[1].words > 0


def test_no_cues_is_one_segment():
    meeting = parse_transcript("Ayesha: Hello.\nBilal: Hi there.\n")
    segments = split_segments(meeting)
    assert len(segments) == 1
    assert segments[0].title == "Opening"


def test_first_utterance_with_cue_titles_first_segment():
    meeting = parse_transcript(
        "Ayesha: First up, pricing. Let's talk money.\nBilal: OK.\n")
    segments = split_segments(meeting)
    assert len(segments) == 1
    assert segments[0].title == "Pricing"


def test_empty_meeting_has_no_segments():
    assert split_segments(parse_transcript("")) == []
