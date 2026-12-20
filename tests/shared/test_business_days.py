"""AUSTRAC SMR deadlines: 24 hours for terrorism financing, otherwise 3 business days after the day the suspicion
is formed, where a business day leaves out weekends and public and bank holidays in the place concerned (AML/CTF
Act s5). Expected dates are from nsw.gov.au/living-in-nsw/public-holidays and each state's own list."""

from datetime import UTC, date, datetime, timedelta

import pytest
from aml_shared.business_days import (
    add_business_days,
    business_days_left,
    holiday,
    is_business_day,
    smr_deadline,
    zone,
)

SYDNEY = zone("NSW")


def local(y: int, m: int, d: int, h: int = 10, place: str = "NSW") -> datetime:
    return datetime(y, m, d, h, tzinfo=zone(place))


def due_day(formed: datetime, place: str = "NSW") -> tuple[date, str]:
    d = smr_deadline(formed, terrorism_financing=False, place=place).astimezone(zone(place))
    return d.date(), d.strftime("%H:%M:%S")


# NSW 2026 and 2027, as published by the NSW Government, including the additional Anzac Day Mondays and the bank
# holiday on the first Monday in August (a bank holiday counts: AML/CTF Act s5).
NSW_HOLIDAYS = [
    "2026-01-01", "2026-01-26", "2026-04-03", "2026-04-06", "2026-04-27", "2026-06-08", "2026-08-03",
    "2026-10-05", "2026-12-25", "2026-12-28",
    "2027-01-01", "2027-01-26", "2027-03-26", "2027-03-29", "2027-04-26", "2027-06-14", "2027-08-02",
    "2027-10-04", "2027-12-27", "2027-12-28",
]  # fmt: skip


@pytest.mark.parametrize("day", NSW_HOLIDAYS)
def test_nsw_weekday_holidays_are_not_business_days(day: str) -> None:
    d = date.fromisoformat(day)
    assert d.weekday() < 5 and holiday(d) is not None and not is_business_day(d)


def test_an_ordinary_weekday_is_a_business_day_and_a_weekend_is_not() -> None:
    assert is_business_day(date(2026, 12, 22))
    assert not is_business_day(date(2026, 12, 19)) and not is_business_day(date(2026, 12, 20))


def test_christmas_and_boxing_day_push_the_deadline_past_the_break() -> None:
    # Wed 23 Dec 2026: Thu 24 is day 1, Fri 25 Christmas, Mon 28 the additional day for Boxing Day, then Tue 29, Wed 30.
    assert due_day(local(2026, 12, 23)) == (date(2026, 12, 30), "23:59:59")
    # Thu 24 Dec 2026: Tue 29, Wed 30, Thu 31.
    assert due_day(local(2026, 12, 24)) == (date(2026, 12, 31), "23:59:59")
    # Christmas 2027 falls on a Saturday, so Mon 27 and Tue 28 are both holidays.
    assert due_day(local(2027, 12, 24)) == (date(2027, 12, 31), "23:59:59")


def test_new_year_is_skipped() -> None:
    # Wed 30 Dec 2026: Thu 31 is day 1, Fri 1 Jan a holiday, then Mon 4 and Tue 5.
    assert due_day(local(2026, 12, 30)) == (date(2027, 1, 5), "23:59:59")


def test_easter_skips_good_friday_and_easter_monday() -> None:
    # Thu 25 Mar 2027: Good Friday 26 and Easter Monday 29 don't count, so Tue 30, Wed 31, Thu 1 Apr.
    assert due_day(local(2027, 3, 25)) == (date(2027, 4, 1), "23:59:59")
    # Easter 2026: formed Thu 2 Apr, then Tue 7, Wed 8, Thu 9.
    assert due_day(local(2026, 4, 2)) == (date(2026, 4, 9), "23:59:59")


def test_suspicion_formed_on_a_holiday_starts_counting_the_next_business_day() -> None:
    assert due_day(local(2027, 3, 26)) == (date(2027, 4, 1), "23:59:59")


def test_nsw_bank_holiday_counts_but_not_in_victoria() -> None:
    # Fri 31 Jul 2026: Monday 3 Aug is the NSW bank holiday, not a Victorian one.
    assert due_day(local(2026, 7, 31)) == (date(2026, 8, 6), "23:59:59")
    assert due_day(local(2026, 7, 31, place="VIC"), "VIC") == (date(2026, 8, 5), "23:59:59")


@pytest.mark.parametrize(
    ("place", "day", "name"),
    [
        ("VIC", date(2026, 11, 3), "Melbourne Cup"),
        ("VIC", date(2026, 9, 25), "AFL Grand Final"),
        ("QLD", date(2026, 5, 4), "Labour Day"),
        ("QLD", date(2026, 10, 5), "King's Birthday"),
        ("WA", date(2026, 6, 1), "Western Australia Day"),
        ("SA", date(2026, 3, 9), "Adelaide Cup"),
        ("TAS", date(2026, 3, 9), "Eight Hours Day"),
        ("ACT", date(2026, 3, 9), "Canberra Day"),
        ("NT", date(2026, 8, 3), "Picnic Day"),
    ],
)
def test_state_holidays_count_only_in_their_own_state(place: str, day: date, name: str) -> None:
    assert name in (holiday(day, place) or "")
    assert not is_business_day(day, place)
    assert name not in (holiday(day, "NSW") or "")


def test_melbourne_cup_moves_a_victorian_deadline_only() -> None:
    # Fri 30 Oct 2026: Victoria loses Tue 3 Nov, NSW doesn't.
    assert due_day(local(2026, 10, 30, place="VIC"), "VIC") == (date(2026, 11, 5), "23:59:59")
    assert due_day(local(2026, 10, 30)) == (date(2026, 11, 4), "23:59:59")


def test_the_local_day_decides_not_the_utc_day() -> None:
    # 20:00 UTC on Tue 15 Dec is 07:00 on Wed 16 Dec in Sydney, so counting starts on Thursday.
    assert due_day(datetime(2026, 12, 15, 20, tzinfo=UTC)) == (date(2026, 12, 21), "23:59:59")


def test_terrorism_financing_is_24_clock_hours_through_weekends_and_holidays() -> None:
    formed = local(2026, 12, 24, 15)
    assert smr_deadline(formed, terrorism_financing=True) == formed + timedelta(hours=24)
    assert smr_deadline(local(2027, 3, 25, 9), terrorism_financing=True) == local(2027, 3, 26, 9)


def test_terrorism_financing_is_never_later_than_the_standard_deadline() -> None:
    for day in range(1, 32):
        formed = local(2026, 12, day, 23)
        assert smr_deadline(formed, True) < smr_deadline(formed, False)


def test_a_naive_time_or_unknown_place_is_refused() -> None:
    with pytest.raises(ValueError, match="time zone"):
        smr_deadline(datetime(2026, 12, 21, 10), terrorism_financing=False)
    with pytest.raises(ValueError, match="unknown state"):
        holiday(date(2026, 12, 21), "XX")


def test_add_business_days_doesnt_count_the_start_day() -> None:
    assert add_business_days(date(2026, 12, 21), 1) == date(2026, 12, 22)
    assert add_business_days(date(2026, 12, 24), 1) == date(2026, 12, 29)


def test_business_days_left_skips_holidays() -> None:
    # From the start of Thu 24 Dec 2026 to the start of Wed 30 Dec: Thu 24 and Tue 29 are the only business days.
    start = datetime(2026, 12, 24, tzinfo=SYDNEY)
    assert business_days_left(start, datetime(2026, 12, 30, tzinfo=SYDNEY)) == 2.0
    # Over Easter 2027, Thu 25 Mar to Tue 30 Mar holds one business day.
    assert business_days_left(datetime(2027, 3, 25, tzinfo=SYDNEY), datetime(2027, 3, 30, tzinfo=SYDNEY)) == 1.0
