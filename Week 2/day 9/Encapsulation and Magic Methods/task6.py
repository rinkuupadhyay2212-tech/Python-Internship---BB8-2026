class Money:
    def __init__(self, amount, currency):
        self.amount = amount
        self.currency = currency.upper()

    def _check_currency(self, other):
        if not isinstance(other, Money):
            return False
        if self.currency != other.currency:
            raise ValueError(f"Cannot compare different currencies: {self.currency} vs {other.currency}")
        return True

    def __lt__(self, other):
        self._check_currency(other)
        return self.amount < other.amount

    def __gt__(self, other):
        self._check_currency(other)
        return self.amount > other.amount

    def __str__(self):
        return f"{self.amount} {self.currency}"

m1 = Money(100, "USD")
m2 = Money(250, "USD")
m3 = Money(8000, "INR")

print("\n6. Money Comparison (__lt__ & __gt__):")
print(f"   {m1} < {m2}:", m1 < m2)
print(f"   {m2} > {m1}:", m2 > m1)
try:
    _ = m1 < m3
except ValueError as err:
    print("   Caught ValueError:", err)