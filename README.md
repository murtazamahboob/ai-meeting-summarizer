# AI Meeting Summarizer

Turn a plain-text meeting transcript into **minutes**: an extractive
summary, decisions, action items with owners and due dates, open
questions, topic segments, and a follow-up email draft.

Offline, deterministic, standard library only — no model, no API key,
no account. It works on text transcripts only; it does not record or
transcribe audio. The bundled demo transcript is synthetic and
fictional (invented people, invented product).

## Demo

```bash
python demo.py            # or: meetingsum demo
```

The bundled Northwind launch sync (29 utterances, 428 words, 35 min
20 s, 4 speakers) produces:

- **Summary** — 8 top-scored sentences, in the order they were said.
  TL;DR: *"Agreed, the retry fix is a blocker for launch."*
- **Decisions (3)** — launch at $29/month; launch date 15 December;
  200 beta users in two waves of 100.
- **Action items (6)** — each with an owner and a resolved due date:
  Bilal fixes the payment retry bug by 2026-12-04, Sara finishes the
  onboarding screens by 2026-12-02, Omar drafts the launch email by
  2026-12-03, Ayesha books the launch review by 2026-12-07, and more.
- **Open questions (3)** — refund policy for the annual plan,
  Spanish localisation at launch, the launch-week plan.
- **Segments (5)** — Opening, Pricing, Launch Date, Beta Rollout,
  Marketing.

## Install & use

```bash
pip install -e .
meetingsum summarize --transcript notes.txt --date 2026-12-01
meetingsum actions    --transcript notes.txt --date 2026-12-01
meetingsum decisions  --transcript notes.txt --date 2026-12-01
meetingsum report     --transcript notes.txt --date 2026-12-01
meetingsum email      --transcript notes.txt --date 2026-12-01
```

Transcript lines look like this (timestamp optional, speaker required):

```
00:04:40 Ayesha: Bilal will fix the payment retry bug by Friday.
Sara: I will finish the onboarding screens by Wednesday.
```

Lines without a speaker continue the previous utterance.

## How it works

- **Parsing** (`transcript.py`) — `HH:MM:SS` / `MM:SS` / `[HH:MM:SS]`
  timestamps, speaker stats, per-speaker word share, meeting duration.
- **Segmentation** (`segment.py`) — splits on explicit agenda cues
  ("next topic", "moving on", "first up", …); titles come from the
  cue's own clause.
- **Extraction** (`extract.py`) — rule-based, and every item keeps its
  source sentence, speaker and utterance number, so nothing is
  invented. Decisions match cues like "we decided" / "let's go with";
  action owners come from `@Name`, "`Name` will/to/should", or "I'll"
  (the speaker); `Action:` lines are always actions.
- **Due dates** (`dates.py`) — resolves "by Friday", "tomorrow",
  "next Monday", "in 2 weeks", "5 Dec", "2026-12-05" against the
  meeting date (`--date`). A bare weekday is the next occurrence
  strictly after the meeting; "next \<weekday\>" is that weekday of
  the following week. Without `--date`, due dates stay unresolved.
- **Summary** (`summarize.py`) — scores every sentence (+3 decision
  cue, +1 topic word, +2 key-point cue, +2 first / +1 last sentence
  of a segment, +1 for numbers, −1 for questions) and keeps the best,
  in meeting order. The summary only reorders sentences that were
  actually said.
- **Reports** (`report.py`) — Markdown minutes with decision and
  action tables, plus a short follow-up email draft.

## Tests

```bash
pip install -r requirements.txt   # pytest only; runtime is stdlib
pip install -e .
python -m pytest -q
```

51/51 tests pass, and the demo output is byte-identical across runs.

## Honest limitations

- Extraction is cue-based: a decision or action phrased without a
  recognised cue is missed, and a cue used jokingly can be picked up.
  Every item cites its source sentence so you can check it.
- Relative due dates ("by Friday") need the meeting date; without it
  they are reported without a resolved date.
- English only, text transcripts only — no audio, no diarisation,
  no speaker identification from voice.
