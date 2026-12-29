from shop.pricing import apply_discount


def test_discount():
    assert apply_discount(2000, 10) == 1800
