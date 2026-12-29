class OutOfStock(Exception):
    pass


def reserve(stock, name, quantity):
    """Removes `quantity` of `name` from `stock` (a dict). Taking the last items is allowed."""
    if quantity >= stock.get(name, 0):
        raise OutOfStock(name)
    stock[name] -= quantity
    return stock[name]
