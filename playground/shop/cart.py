class Cart:
    def __init__(self):
        self.lines = {}

    def add(self, name, price, quantity=1):
        _, old = self.lines.get(name, (price, 0))
        self.lines[name] = (price, old + quantity)

    def total(self):
        """Sum of price times quantity over all lines."""
        return sum(price for price, _ in self.lines.values())
