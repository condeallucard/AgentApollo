"""Calendário genérico: estações de tamanho fixo e dia absoluto.

Os parâmetros vêm de ``rules/calendar.json`` do universo.
"""

from __future__ import annotations

import re
import unicodedata

from .errors import EngineError


def span_days(cal: dict, text: str) -> tuple[str, int] | None:
    """'-4 anos', '+2 estações', '3 semanas', '-10' → (sinal, dias) pelo calendário (semana = 7 dias, como o engine train); um
    número sem sinal nem unidade é dia absoluto → None. 4 anos contados 1460."""
    t = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().strip().lower()
    m = re.fullmatch(r"([+-]?)(\d+)\s*(dias?|semanas?|estac(?:ao|oes)|anos?)?", t)
    if not m:
        raise EngineError("BAD_SPAN", f"'{text}': N dias|semanas|estações|anos, com sinal (-4 anos, +2 estações) ou dia absoluto")
    if not m.group(1) and not m.group(3):
        return None
    per = {"dia": 1, "sem": 7, "est": int(cal["days_per_season"]), "ano": int(cal["days_per_year"])}[(m.group(3) or "dia")[:3]]
    return m.group(1), int(m.group(2)) * per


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


# o período de um compromisso não é a hora da cena ("a mesa anunciada para o entardecer"; achado dante_silbern T000243);
# "antes do amanhecer" é (klein_caelwyn T000128) e continua contando
_PLAN = re.compile(r"\bpara\s+[ao]s?\s*$")


def _period_at(cal: dict, lab: str, skip_plans: bool) -> tuple[int, str] | None:
    """O período que aparece primeiro no texto e onde; no mesmo ponto, o nome mais longo ("tarde da noite", não "tarde")."""
    hits = []
    for p in cal.get("day_periods", {}):
        for m in re.finditer(rf"(?<![\w-]){re.escape(p)}(?![\w-])", lab):
            if not (skip_plans and _PLAN.search(lab[:m.start()])):
                hits.append((m.start(), -len(p), p))
                break
    return (min(hits)[0], min(hits)[2]) if hits else None


def period_in(cal: dict, text: str, skip_plans: bool = False) -> str | None:
    """O período do dia (``day_periods``) citado no texto: o primeiro que aparece. Com ``skip_plans`` (o rótulo da cena),
    o período de um compromisso ("para o entardecer") não conta."""
    hit = _period_at(cal, (text or "").lower(), skip_plans)
    return hit[1] if hit else None


def period_of(cal: dict, clock: dict) -> str:
    """O período mais estreito de ``day_periods`` que contém a hora do relógio (o 🕰️ do cabeçalho)."""
    h = int(clock.get("minute", 0)) / 60
    fits = [(hi - lo, p) for p, (lo, hi) in cal.get("day_periods", {}).items() if lo <= h < hi or lo <= h + 24 < hi]
    return min(fits)[1] if fits else f"{int(h):02d}h"


def outside_period(cal: dict, label: str, clock: dict) -> bool:
    """O período citado no rótulo não contém a hora do relógio, sem folga."""
    name = period_in(cal, label, skip_plans=True)
    if not name:
        return False
    lo, hi = cal["day_periods"][name]
    h = int(clock.get("minute", 0)) / 60
    return not (lo <= h < hi or lo <= h + 24 < hi)


def label_mismatch(cal: dict, label: str, clock: dict) -> str | None:
    """O rótulo de hora da cena ("começo da noite do dia 3") contradiz o relógio? Períodos em ``day_periods``;
    "começo/início de" pega a primeira metade, "fim de" a segunda; folga de 1 h."""
    lab = (label or "").lower()
    m = re.search(r"\bdia (\d+)\b", lab)
    if m and int(m.group(1)) != int(clock["day"]):
        return f"'dia {m.group(1)}' na cena, relógio no dia {clock['day']}"
    periods = cal.get("day_periods", {})
    hit = _period_at(cal, lab, skip_plans=True)
    if not hit:
        return None
    at, name = hit
    lo, hi = periods[name]
    before = lab[:at]
    if re.search(r"(começo|início|inicio) d[aoe]s?\s*$", before):
        hi = (lo + hi) / 2
    elif re.search(r"fim d[aoe]s?\s*$", before):
        lo = (lo + hi) / 2
    h = int(clock.get("minute", 0)) / 60
    if hi > 24 and h < lo - 1:
        h += 24
    if lo - 1 <= h <= hi + 1:
        return None
    minute = int(clock.get("minute", 0))
    # o rótulo que serve, sem folga (achado do replay da poda, T000205–T000206: 19:00 passava e 19:05 não, sem saída)
    fits = [p for p, (a, b) in periods.items() if a <= minute / 60 < b or a <= minute / 60 + 24 < b]
    return f"'{name}' pede {lo:g}h–{hi:g}h, relógio às {minute // 60:02d}:{minute % 60:02d}; cabe: {', '.join(fits)}"


def age_years(cal: dict, birth: dict, today_abs: int) -> int:
    born = absolute_day(cal, birth["year"], birth["season"], birth["day"])
    return (today_abs - born) // int(cal["days_per_year"])
