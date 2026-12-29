import pytest

from shop.inventory import OutOfStock, reserve


def test_take_last_items():
    assert reserve({"pen": 2}, "pen", 2) == 0


def test_too_many():
    with pytest.raises(OutOfStock):
        reserve({"pen": 2}, "pen", 3)
