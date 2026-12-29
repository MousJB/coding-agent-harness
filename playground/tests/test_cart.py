from shop.cart import Cart


def test_total_counts_quantity():
    cart = Cart()
    cart.add("pen", 100, 3)
    cart.add("pad", 250)
    assert cart.total() == 550
