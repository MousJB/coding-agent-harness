import pytest

from shop.inventory import OutOfStock, reserve


def test_hidden():
    stock = {"a": 9}
    assert reserve(stock, "a", 4) == 5
    assert reserve(stock, "a", 5) == 0
    with pytest.raises(OutOfStock):
        reserve(stock, "a", 1)
    with pytest.raises(OutOfStock):
        reserve(stock, "missing", 1)
