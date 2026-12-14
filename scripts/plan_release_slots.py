#!/usr/bin/env python3
"""Planeja quatro datas futuras sem agendar e sem alterar os horários oficiais."""
import argparse
from datetime import date, datetime, time, timedelta
import json
import sys
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Fortaleza")
OFFICIAL_SLOTS = ((1, 18), (3, 10), (5, 10), (6, 18))


class SlotError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise SlotError(message)


def publication_slots(now=None, preferred_monday=date(2026, 12, 21),
                      margin_hours=2):
    now = now or datetime.now(TZ)
    require(now.tzinfo is not None, "Agora precisa conter fuso horário")
    require(preferred_monday.weekday() == 0, "A semana precisa começar na segunda")
    monday = preferred_monday
    while True:
        aware = [
            datetime.combine(monday + timedelta(days=weekday),
                             time(hour=hour), tzinfo=TZ)
            for weekday, hour in OFFICIAL_SLOTS
        ]
        if aware[0] >= now.astimezone(TZ) + timedelta(hours=margin_hours):
            break
        monday += timedelta(days=7)
    require([value.weekday() for value in aware] == [1, 3, 5, 6],
            "Dias oficiais foram alterados")
    require([value.hour for value in aware] == [18, 10, 10, 18],
            "Horários oficiais foram alterados")
    return tuple(value.replace(tzinfo=None).isoformat(timespec="minutes")
                 for value in aware)


def self_test():
    before = datetime(2026, 12, 14, 9, 0, tzinfo=TZ)
    assert publication_slots(before) == (
        "2026-12-22T18:00", "2026-12-24T10:00",
        "2026-12-26T10:00", "2026-12-27T18:00")
    late = datetime(2026, 12, 22, 17, 0, tzinfo=TZ)
    assert publication_slots(late) == (
        "2026-12-29T18:00", "2026-12-31T10:00",
        "2027-01-02T10:00", "2027-01-03T18:00")
    try:
        publication_slots(before, preferred_monday=date(2026, 12, 22))
    except SlotError:
        pass
    else:
        raise AssertionError("Início fora da segunda-feira foi aceito")
    print("SELF-TEST: horários oficiais preservados; semana vencida é rolada")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    print(json.dumps({"timezone": "America/Fortaleza",
                      "status": "planned_not_scheduled",
                      "slots": publication_slots()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except SlotError as exc:
        print("BLOQUEADO: " + str(exc), file=sys.stderr)
        sys.exit(2)
