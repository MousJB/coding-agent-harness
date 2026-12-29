from datetime import date

from shop.delivery import add_business_days


def test_hidden():
    assert add_business_days(date(2026, 3, 2), 0) == date(2026, 3, 2)
    assert add_business_days(date(2026, 3, 2), 10) == date(2026, 3, 16)
    assert add_business_days(date(2026, 3, 7), 1) == date(2026, 3, 9)  # from a Saturday
