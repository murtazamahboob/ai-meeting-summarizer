import pytest

from meetingsum.transcript import (
    Meeting,
    parse_time_to_seconds,
    parse_transcript,
    split_sentences,
)

SIMPLE = """00:00:00 Ayesha: Hello everyone.
00:01:30 Bilal: Hi Ayesha, the build is ready.
Ayesha: Great, let's ship it.
still talking here
"""


def test_parse_timestamps_and_speakers():
    meeting = parse_transcript(SIMPLE)
    assert len(meeting.utterances) == 3
    assert meeting.utterances[0].speaker == "Ayesha"
    assert meeting.utterances[0].start_seconds == 0
    assert meeting.utterances[1].start_seconds == 90
    assert meeting.utterances[2].start_seconds is None


def test_continuation_line_appends():
    meeting = parse_transcript(SIMPLE)
    assert meeting.utterances[2].text == "Great, let's ship it. still talking here"


def test_speakers_in_first_appearance_order():
    meeting = parse_transcript(SIMPLE)
    assert meeting.speakers == ["Ayesha", "Bilal"]


def test_word_count_and_duration():
    meeting = parse_transcript(SIMPLE)
    assert meeting.word_count == 2 + 5 + 8
    assert meeting.duration_seconds == 90


def test_duration_none_without_two_timestamps():
    meeting = parse_transcript("Ayesha: Hello.\nBilal: Hi.\n")
    assert meeting.duration_seconds is None


def test_speaker_stats_shares_sum_to_one():
    meeting = parse_transcript(SIMPLE)
    stats = meeting.speaker_stats()
    assert stats[0]["speaker"] == "Ayesha"
    assert stats[0]["utterances"] == 2
    assert abs(sum(entry["share"] for entry in stats) - 1.0) < 0.002


def test_bracketed_timestamp_and_blank_lines():
    meeting = parse_transcript("\n[00:02:00] Omar: Hello.\n\n")
    assert meeting.utterances[0].start_seconds == 120
    assert meeting.utterances[0].speaker == "Omar"


def test_unparseable_first_line_raises():
    with pytest.raises(ValueError, match="line 1"):
        parse_transcript("just some words with no speaker\n")


def test_parse_time_variants():
    assert parse_time_to_seconds("00:00") == 0
    assert parse_time_to_seconds("01:30") == 90
    assert parse_time_to_seconds("01:02:03") == 3723


def test_parse_time_invalid_raises():
    with pytest.raises(ValueError):
        parse_time_to_seconds("not-a-time")


def test_split_sentences_keeps_punctuation():
    assert split_sentences("Hello world. How are you? Fine!") == [
        "Hello world.", "How are you?", "Fine!"]


def test_sentences_pairs_speaker_and_index():
    meeting = parse_transcript("Ayesha: One. Two.\nBilal: Three.\n")
    assert meeting.sentences() == [
        (0, "Ayesha", "One."), (0, "Ayesha", "Two."),
        (1, "Bilal", "Three.")]
