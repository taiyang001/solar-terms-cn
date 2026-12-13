# solar-terms-cn 二十四节气精确计算

Compute the 24 Chinese solar terms （二十四节气） astronomically — by the Sun's
apparent ecliptic longitude （定气法）, in Beijing time, with **zero dependencies**.

大多数节气库要么硬编码年份表（查不到表外年份），要么只给日期不给时刻。
这个库直接算天文：每个节气始于太阳视黄经跨过 15° 的整数倍（春分 = 0°），
任意年份都能算，精确到分钟，与紫金山天文台公布值误差在数分钟内。

## Why

- **Any year, no lookup tables** — pure astronomy (Meeus low-precision solar
  position + bisection on ecliptic longitude), not a hardcoded calendar.
- **Minute-level instants**, not just dates — what BaZi （八字） month
  boundaries (the 12 节）, festival reminders and calendar apps actually need.
- **Beijing time (UTC+8)** throughout, matching Chinese calendar convention:
  one instant nationwide, regardless of local longitude.
- **Zero dependencies**, Python ≥ 3.10, MIT licensed.

## Quick start

```python
from solar_terms import all_terms, current_term, next_term, term_instant

term_instant(2026, "冬至")
# datetime(2026, 12, 22, 4, 49, tzinfo=Asia/Shanghai)

for name, when in all_terms(2026):
    print(name, when.strftime("%Y-%m-%d %H:%M"))
# 小寒 2026-01-05 16:19
# 大寒 2026-01-20 09:41
# 立春 2026-02-04 03:55
# ...

current_term()   # ('大雪', ...) — the term in effect right now
next_term()      # ('冬至', ...) — when the next one begins
```

## API

| Function | Returns |
| --- | --- |
| `term_instant(year, term)` | Beijing-time instant a named term begins |
| `all_terms(year)` | all 24 terms of a year, chronological |
| `current_term(dt=None)` | term in effect at `dt` |
| `next_term(dt=None)` | next term after `dt` |
| `solar_longitude(dt)` | Sun's apparent ecliptic longitude, degrees |
| `JIE_NAMES` | the 12 节 that start BaZi months |

## How it works

定气法 (fixed-qi method, in use since the Qing 时宪历 of 1645): the ecliptic
is divided into 24 equal 15° arcs. Because Earth's orbit is elliptical, term
intervals vary — about 14 days in winter, 16 in summer — which a naive
"year ÷ 24" （平气法） table gets wrong. This library computes the Sun's
apparent longitude for any instant and bisects for the crossing moment.

## Accuracy

Low-precision solar position (~0.01° in longitude) puts instants within a few
minutes of 紫金山天文台 published values, e.g. 2026 大雪： computed
2026-12-07 10:49 vs published 10:52; 冬至： 04:49 vs 04:50.
Good enough for calendars, reminders and BaZi month boundaries; not a
replacement for ephemeris-grade computation.

## Tests

```bash
python -m pytest tests -q
```

## License

MIT
