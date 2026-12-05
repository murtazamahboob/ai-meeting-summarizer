"""Resolve relative due-date phrases against the meeting date.

Understood phrases (case-insensitive): "today", "tomorrow", "EOD" /
"end of day", "end of week", "next week", "in N days", "in N weeks",
a weekday ("by Friday", "next Monday", "on Tuesday"), and explicit
dates ("5 Dec", "5 December", "Dec 5", "2026-12-05", "05/12/2026"
day-first). A bare weekday means the next occurrence strictly after
the meeting date; "next <weekday>" means that weekday of next week.
Returns ``None`` when the phrase cannot be understood.
"""

from __future__ import annotations

import re
from datetime import date, timedelta

WEEKDAYS = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
    "friday": 4, "saturday": 5, "sunday": 6,
}
MONTHS = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7,
    "july": 7, "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12,
    "december": 12,
}

_ISO_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
_DMY_RE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")
_DAY_MONTH_RE = re.compile(
    r"^(\d{1,2})(?:st|nd|rd|th)?\s+([a-z]+)(?:\s+(\d{4}))?$")
_MONTH_DAY_RE = re.compile(
    r"^([a-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+(\d{4}))?$")
_IN_DAYS_RE = re.compile(r"^in\s+(\d+)\s+days?$")
_IN_WEEKS_RE = re.compile(r"^in\s+(\d+)\s+weeks?$")
_WEEKDAY_RE = re.compile(r"^(?:next\s+)?(monday|tuesday|wednesday|thursday|friday|saturday|sunday)$")


def _next_weekday(from_date: date, weekday: int, strict: bool) -> date:
    delta = (weekday - from_date.weekday()) % 7
    if strict and delta == 0:
        delta = 7
    return from_date + timedelta(days=delta)


def resolve_due(phrase: str, meeting_date: date) -> date | None:
    text = phrase.strip().lower()
    text = re.sub(r"^(by|on|before|due)\s+", "", text).strip()
    if text in ("today", "eod", "end of day", "cob", "close of business"):
        return meeting_date
    if text == "tomorrow":
        return meeting_date + timedelta(days=1)
    if text == "end of week":
        return _next_weekday(meeting_date, 4, strict=False)  # Friday
    if text == "next week":
        # Monday of next week.
        days = (7 - meeting_date.weekday()) % 7 or 7
        return meeting_date + timedelta(days=days)
    match = _ISO_RE.match(text)
    if match:
        year, month, day = (int(g) for g in match.groups())
        try:
            return date(year, month, day)
        except ValueError:
            return None
    match = _DMY_RE.match(text)
    if match:
        day, month, year = (int(g) for g in match.groups())
        try:
            return date(year, month, day)
        except ValueError:
            return None
    match = _DAY_MONTH_RE.match(text)
    if match:
        day, month_name, year_group = match.groups()
        month = MONTHS.get(month_name)
        if month is None:
            return None
        year = int(year_group) if year_group else meeting_date.year
        candidate = _safe_date(year, month, int(day))
        if candidate is not None and candidate < meeting_date and not year_group:
            candidate = _safe_date(year + 1, month, int(day))
        return candidate
    match = _MONTH_DAY_RE.match(text)
    if match:
        month_name, day, year_group = match.groups()
        month = MONTHS.get(month_name)
        if month is None:
            return None
        year = int(year_group) if year_group else meeting_date.year
        candidate = _safe_date(year, month, int(day))
        if candidate is not None and candidate < meeting_date and not year_group:
            candidate = _safe_date(year + 1, month, int(day))
        return candidate
    match = _IN_DAYS_RE.match(text)
    if match:
        return meeting_date + timedelta(days=int(match.group(1)))
    match = _IN_WEEKS_RE.match(text)
    if match:
        return meeting_date + timedelta(weeks=int(match.group(1)))
    match = _WEEKDAY_RE.match(text)
    if match:
        weekday = WEEKDAYS[match.group(1)]
        first = _next_weekday(meeting_date, weekday, strict=True)
        if text.startswith("next "):
            return first + timedelta(days=7)
        return first
    return None


def _safe_date(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:
        return None
