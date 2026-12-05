from datetime import date

from meetingsum.dates import resolve_due

# Tuesday 1 December 2026 — the demo meeting date.
D = date(2026, 12, 1)


def test_today_tomorrow_eod():
    assert resolve_due("today", D) == D
    assert resolve_due("tomorrow", D) == date(2026, 12, 2)
    assert resolve_due("EOD", D) == D
    assert resolve_due("end of day", D) == D


def test_end_of_week_is_friday():
    assert resolve_due("end of week", D) == date(2026, 12, 4)


def test_next_week_is_next_monday():
    assert resolve_due("next week", D) == date(2026, 12, 7)


def test_bare_weekday_is_next_occurrence():
    assert resolve_due("by Friday", D) == date(2026, 12, 4)
    assert resolve_due("on Wednesday", D) == date(2026, 12, 2)
    assert resolve_due("by Monday", D) == date(2026, 12, 7)
    # Same weekday as the meeting: strictly the following week.
    assert resolve_due("by Tuesday", D) == date(2026, 12, 8)


def test_next_weekday_is_the_week_after():
    assert resolve_due("next Friday", D) == date(2026, 12, 11)
    assert resolve_due("next Monday", D) == date(2026, 12, 14)


def test_relative_days_and_weeks():
    assert resolve_due("in 2 days", D) == date(2026, 12, 3)
    assert resolve_due("in 1 week", D) == date(2026, 12, 8)
    assert resolve_due("in 2 weeks", D) == date(2026, 12, 15)


def test_explicit_dates():
    assert resolve_due("5 Dec", D) == date(2026, 12, 5)
    assert resolve_due("Dec 5", D) == date(2026, 12, 5)
    assert resolve_due("5 December 2026", D) == date(2026, 12, 5)
    assert resolve_due("2026-12-05", D) == date(2026, 12, 5)
    assert resolve_due("05/12/2026", D) == date(2026, 12, 5)
    assert resolve_due("by 5th Dec", D) == date(2026, 12, 5)


def test_past_date_without_year_rolls_to_next_year():
    assert resolve_due("30 November", D) == date(2027, 11, 30)


def test_unparseable_and_impossible_return_none():
    assert resolve_due("sometime soon", D) is None
    assert resolve_due("32 Dec", D) is None
    assert resolve_due("2026-13-01", D) is None
