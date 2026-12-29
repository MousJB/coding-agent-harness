from shop.pricing import apply_discount


def test_hidden():
    assert apply_discount(999, 15) == 849
    assert apply_discount(500, 0) == 500
    assert apply_discount(500, 100) == 0
