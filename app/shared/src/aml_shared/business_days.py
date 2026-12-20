"""AUSTRAC SMR deadlines and the business days they count (decision 0086).

AML/CTF Act s5: a business day is a day other than a Saturday, a Sunday or a public or bank holiday in the place
concerned. An SMR is due 24 hours after forming the suspicion if it relates to terrorism financing, and otherwise
within 3 business days after the day the suspicion was formed. Holidays come from the pinned `holidays` package,
national plus the state's or territory's own, public and bank holidays both."""

from datetime import date, datetime, time, timedelta
from functools import cache
from zoneinfo import ZoneInfo

import holidays

# The fictional bank is in Sydney, so NSW is the place concerned unless a caller names another.
PLACE = "NSW"
TIMEZONES = {
    "ACT": "Australia/Sydney",
    "NSW": "Australia/Sydney",
    "NT": "Australia/Darwin",
    "QLD": "Australia/Brisbane",
    "SA": "Australia/Adelaide",
    "TAS": "Australia/Hobart",
    "VIC": "Australia/Melbourne",
    "WA": "Australia/Perth",
}
TF_WINDOW = timedelta(hours=24)
STANDARD_DAYS = 3


def zone(place: str = PLACE) -> ZoneInfo:
    return ZoneInfo(TIMEZONES[place])


@cache
def _holidays(place: str, year: int) -> dict[date, str]:
    days = holidays.country_holidays(
        "AU", subdiv=place, years=year, categories=(holidays.PUBLIC, holidays.BANK), language="en_AU"
    )
    return dict(days.items())


def holiday(day: date, place: str = PLACE) -> str | None:
    """The holiday's name, or None when the day isn't a public or bank holiday in the place."""
    if place not in TIMEZONES:
        raise ValueError(f"unknown state or territory: {place}")
    return _holidays(place, day.year).get(day)


def is_business_day(day: date, place: str = PLACE) -> bool:
    return day.weekday() < 5 and holiday(day, place) is None


def add_business_days(day: date, n: int, place: str = PLACE) -> date:
    """The nth business day after `day`, not counting `day` itself."""
    while n:
        day += timedelta(days=1)
        if is_business_day(day, place):
            n -= 1
    return day


def smr_deadline(formed_at: datetime, terrorism_financing: bool, place: str = PLACE) -> datetime:
    """When the SMR is due, in UTC. 24 clock hours for terrorism financing; otherwise the end of the third business
    day after the local day the suspicion was formed."""
    if formed_at.tzinfo is None:
        raise ValueError("formed_at needs a time zone")
    if terrorism_financing:
        return formed_at + TF_WINDOW
    tz = zone(place)
    last = add_business_days(formed_at.astimezone(tz).date(), STANDARD_DAYS, place)
    end = datetime.combine(last + timedelta(days=1), time(), tz)
    return (end - timedelta(seconds=1)).astimezone(ZoneInfo("UTC"))


def business_days_left(now: datetime, deadline: datetime, place: str = PLACE) -> float:
    """Business days from now to the deadline, in fractions of a day, counted on the place's local calendar;
    negative clock days once it's past."""
    if deadline <= now:
        return -(now - deadline).total_seconds() / 86400
    tz = zone(place)
    t, end, days = now.astimezone(tz), deadline.astimezone(tz), 0.0
    while t < end:
        midnight = datetime.combine(t.date() + timedelta(days=1), time(), tz)
        step = min(end, midnight)
        if is_business_day(t.date(), place):
            days += (step - t).total_seconds() / 86400
        t = step
    return days
