import pytest

from mtl.ics import parse_ics


def cal(*lines):
    return "\r\n".join(["BEGIN:VCALENDAR", "BEGIN:VEVENT", *lines, "END:VEVENT", "END:VCALENDAR"])


def one(*lines):
    return parse_ics(cal("SUMMARY:x", *lines))[0]


def test_utc_becomes_montreal_date():
    e = one("DTSTART:20270113T000000Z", "DTEND:20270113T020000Z")
    assert (e["start"], e["time"], e["end"]) == ("2027-01-12", "19:00", "2027-01-12")


def test_tzid_and_floating_times():
    assert one("DTSTART;TZID=America/Toronto:20270112T190000")["time"] == "19:00"
    assert one("DTSTART;TZID=America/Vancouver:20270112T220000")["start"] == "2027-01-13"
    assert one("DTSTART;TZID=Nope/Nope:20270112T190000")["time"] == "19:00"


def test_all_day_end_is_exclusive():
    e = one("DTSTART;VALUE=DATE:20270224", "DTEND;VALUE=DATE:20270227")
    assert (e["start"], e["end"], e["time"]) == ("2027-02-24", "2027-02-26", None)


def test_party_past_midnight_is_one_day():
    assert one("DTSTART;TZID=America/Toronto:20270112T200000", "DTEND;TZID=America/Toronto:20270113T010000")["end"] == "2027-01-12"


def test_folding_escapes_params_and_nested_alarm():
    e = parse_ics(cal("SUMMARY:Bagels\\, beer ", " and Go", "DTSTART:20270112T190000Z",
                      'LOCATION;X="a:b":Rue X', "BEGIN:VALARM", "DESCRIPTION:alarm", "END:VALARM", "DESCRIPTION:real"))[0]
    assert e["summary"] == "Bagels, beer and Go"
    assert e["location"] == "Rue X" and e["description"] == "real"


def test_bad_event_is_skipped_and_non_calendar_raises():
    assert parse_ics(cal("SUMMARY:x", "DTSTART:garbage")) == []
    with pytest.raises(ValueError):
        parse_ics("<html>rate limited</html>")
