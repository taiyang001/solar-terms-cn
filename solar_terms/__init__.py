"""solar-terms-cn: precise Chinese solar terms (二十四节气) by ecliptic longitude.

Terms are computed astronomically (定气法): each term begins when the Sun's
apparent ecliptic longitude crosses a multiple of 15 degrees, 春分 = 0°.
Instants are returned in Beijing time (UTC+8), matching the convention used
by Chinese calendars and BaZi month boundaries (the 12 节).
"""
from .core import (
    TERM_NAMES,
    JIE_NAMES,
    solar_longitude,
    term_instant,
    all_terms,
    current_term,
    next_term,
)

__all__ = [
    "TERM_NAMES",
    "JIE_NAMES",
    "solar_longitude",
    "term_instant",
    "all_terms",
    "current_term",
    "next_term",
]
__version__ = "0.1.0"
