"""Core astronomy: apparent solar longitude and term instants.

Uses the low-precision solar position algorithm from Meeus,
*Astronomical Algorithms* (accuracy ~0.01 degree in longitude),
which puts term instants within a few minutes of published values.
No third-party dependencies.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

BEIJING = timezone(timedelta(hours=8), name="Asia/Shanghai")

# Order starting at 春分 (longitude 0), each step +15 degrees.
TERM_NAMES = [
    "春分", "清明", "谷雨", "立夏", "小满", "芒种",
    "夏至", "小暑", "大暑", "立秋", "处暑", "白露",
    "秋分", "寒露", "霜降", "立冬", "小雪", "大雪",
    "冬至", "小寒", "大寒", "立春", "雨水", "惊蛰",
]

# The 12 节 that start BaZi months, in calendar order from 立春.
JIE_NAMES = ["立春", "惊蛰", "清明", "立夏", "芒种", "小暑",
             "立秋", "白露", "寒露", "立冬", "大雪", "小寒"]


def _julian_day(dt: datetime) -> float:
    """Julian day for an aware datetime."""
    utc = dt.astimezone(timezone.utc)
    y, m = utc.year, utc.month
    d = utc.day + (utc.hour + utc.minute / 60 + utc.second / 3600) / 24
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524.5


def solar_longitude(dt: datetime) -> float:
    """Apparent ecliptic longitude of the Sun in degrees, 0-360."""
    t = (_julian_day(dt) - 2451545.0) / 36525.0
    l0 = 280.46646 + t * (36000.76983 + 0.0003032 * t)
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    m_rad = math.radians(m)
    c = ((1.914602 - t * (0.004817 + 0.000014 * t)) * math.sin(m_rad)
         + (0.019993 - 0.000101 * t) * math.sin(2 * m_rad)
         + 0.000289 * math.sin(3 * m_rad))
    true_long = l0 + c
    omega = 125.04 - 1934.136 * t
    apparent = true_long - 0.00569 - 0.00478 * math.sin(math.radians(omega))
    return apparent % 360.0


def _angle_diff(a: float, b: float) -> float:
    """Signed smallest difference a-b in degrees, -180..180."""
    return (a - b + 180.0) % 360.0 - 180.0


def term_instant(year: int, term: str) -> datetime:
    """Beijing-time instant when `term` begins in calendar `year`.

    Example: term_instant(2026, "冬至") -> 2026-12-22 ~04:49 +08:00.
    """
    if term not in TERM_NAMES:
        raise ValueError(f"unknown term: {term!r}")
    target = TERM_NAMES.index(term) * 15.0
    # Search window: the whole calendar year, bisected on longitude.
    lo = datetime(year, 1, 1, tzinfo=BEIJING)
    hi = datetime(year + 1, 1, 1, tzinfo=BEIJING)
    # Longitude increases monotonically; unwrap by scanning coarse steps
    # to find the bracket where it crosses the target.
    step = timedelta(days=5)
    prev_t, prev_d = lo, _angle_diff(solar_longitude(lo), target)
    t = lo
    while t < hi:
        t = min(t + step, hi)
        d = _angle_diff(solar_longitude(t), target)
        if prev_d < 0 <= d and (d - prev_d) < 180:
            lo_b, hi_b = prev_t, t
            for _ in range(60):
                mid = lo_b + (hi_b - lo_b) / 2
                if _angle_diff(solar_longitude(mid), target) < 0:
                    lo_b = mid
                else:
                    hi_b = mid
            return hi_b.replace(second=0, microsecond=0)
        prev_t, prev_d = t, d
    raise RuntimeError(f"term {term} not found in {year}")


def all_terms(year: int) -> list[tuple[str, datetime]]:
    """All 24 terms of a calendar year, in chronological order."""
    pairs = [(name, term_instant(year, name)) for name in TERM_NAMES]
    return sorted(pairs, key=lambda p: p[1])


def current_term(dt: datetime | None = None) -> tuple[str, datetime]:
    """The term in effect at `dt` (default: now, Beijing time)."""
    dt = dt or datetime.now(BEIJING)
    candidates = all_terms(dt.year - 1) + all_terms(dt.year)
    past = [(n, t) for n, t in candidates if t <= dt]
    return past[-1]


def next_term(dt: datetime | None = None) -> tuple[str, datetime]:
    """The next term to begin after `dt` (default: now, Beijing time)."""
    dt = dt or datetime.now(BEIJING)
    candidates = all_terms(dt.year) + all_terms(dt.year + 1)
    future = [(n, t) for n, t in candidates if t > dt]
    return future[0]
