from datetime import date

from shop.delivery import add_business_days


def test_skips_weekend():
    assert add_business_days(date(2026, 1, 2), 1) == date(2026, 1, 5)  # Friday -> Monday
