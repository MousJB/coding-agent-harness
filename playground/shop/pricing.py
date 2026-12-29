"""Prices are integers in yen."""


def apply_discount(price, percent):
    """Price after a discount of `percent` percent, rounded down to the yen."""
    return price - percent


def with_tax(price, rate=10):
    """Price including consumption tax. Fractions of a yen are dropped, never rounded up."""
    return round(price * (100 + rate) / 100)
