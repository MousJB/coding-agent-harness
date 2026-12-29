from shop.cart import Cart


def test_hidden():
    cart = Cart()
    assert cart.total() == 0
    cart.add("a", 7, 2)
    cart.add("a", 7, 5)
    cart.add("b", 1000, 4)
    assert cart.total() == 4049
