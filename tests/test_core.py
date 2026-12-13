from datetime import datetime, timedelta

from solar_terms import all_terms, current_term, next_term, term_instant
from solar_terms.core import BEIJING


def test_known_instants_2026():
    # Published values (紫金山天文台): 大雪 2026-12-07 10:52,
    # 冬至 2026-12-22 04:50. Low-precision algorithm: allow 10 minutes.
    daxue = term_instant(2026, "大雪")
    assert abs(daxue - datetime(2026, 12, 7, 10, 52, tzinfo=BEIJING)) < timedelta(minutes=10)
    dongzhi = term_instant(2026, "冬至")
    assert abs(dongzhi - datetime(2026, 12, 22, 4, 50, tzinfo=BEIJING)) < timedelta(minutes=10)


def test_all_terms_chronological_and_complete():
    terms = all_terms(2027)
    assert len(terms) == 24
    assert [t for _, t in terms] == sorted(t for _, t in terms)
    assert terms[0][0] == "小寒"


def test_current_and_next():
    dt = datetime(2026, 12, 13, 12, 0, tzinfo=BEIJING)
    assert current_term(dt)[0] == "大雪"
    assert next_term(dt)[0] == "冬至"
