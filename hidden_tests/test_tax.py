from shop.pricing import with_tax


def test_hidden():
    assert with_tax(199, 8) == 214
    assert with_tax(999) == 1098
    assert with_tax(10**15 + 9) == 1100000000000009
