"""Calendário genérico: estações de tamanho fixo e dia absoluto.

Os parâmetros vêm de ``rules/calendar.json`` do universo.
"""

from __future__ import annotations

from .errors import EngineError


def absolute_day(cal: dict, year: int, season: str, day: int) -> int:
    seasons = cal["seasons"]
    if season not in seasons:
        raise EngineError("BAD_SEASON", f"estação desconhecida: {season}")
    per = int(cal["days_per_season"])
    if not 1 <= int(day) <= per:
        raise EngineError("BAD_DAY", f"dia fora da estação: {day}")
    return int(year) * int(cal["days_per_year"]) + seasons.index(season) * per + (int(day) - 1)


def from_absolute(cal: dict, absday: int) -> tuple[int, str, int]:
    per_year = int(cal["days_per_year"])
    per = int(cal["days_per_season"])
    year, rest = divmod(int(absday), per_year)
    sidx, d0 = divmod(rest, per)
    return year, cal["seasons"][sidx], d0 + 1


def clock_absolute(cal: dict, clock: dict) -> int:
    return absolute_day(cal, clock["year"], clock["season"], clock["day"])


def advance(cal: dict, clock: dict, minutes: int) -> dict:
    if minutes < 0:
        raise EngineError("TIME_BACKWARDS", "o tempo do jogo não anda para trás")
    mpd = int(cal["minutes_per_day"])
    total = clock_absolute(cal, clock) * mpd + int(clock.get("minute", 0)) + int(minutes)
    absday, minute = divmod(total, mpd)
    year, season, day = from_absolute(cal, absday)
    new = dict(clock)
    new.update({"year": year, "season": season, "day": day, "minute": minute, "absolute_day": absday})
    return new


def label(cal: dict, clock: dict) -> str:
    names = cal.get("season_labels", {})
    minute = int(clock.get("minute", 0))
    return (
        f"K{clock['year']} {names.get(clock['season'], clock['season'])} {clock['day']}, "
        f"{minute // 60:02d}:{minute % 60:02d}"
    )


def age_years(cal: dict, birth: dict, today_abs: int) -> int:
    born = absolute_day(cal, birth["year"], birth["season"], birth["day"])
    return (today_abs - born) // int(cal["days_per_year"])
