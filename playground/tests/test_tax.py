from shop.pricing import with_tax


def test_tax_drops_fractions():
    assert with_tax(105) == 115


def test_tax_exact():
    assert with_tax(1000) == 1100
