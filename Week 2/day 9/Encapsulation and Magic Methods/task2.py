class Fraction:
    def __init__(self, numerator, denominator):
        if denominator == 0:
            raise ValueError("Denominator cannot be zero.")
        self.numerator = numerator
        self.denominator = denominator

    def __add__(self, other):
        if not isinstance(other, Fraction):
            return NotImplemented
        new_num = (self.numerator * other.denominator) + (other.numerator * self.denominator)
        new_den = self.denominator * other.denominator
        divisor = math.gcd(new_num, new_den)
        return Fraction(new_num // divisor, new_den // divisor)

    def __str__(self):
        return f"{self.numerator}/{self.denominator}"

f1 = Fraction(1, 2)
f2 = Fraction(1, 3)
print("\n2. Fraction Addition (__add__):")
print(f"   {f1} + {f2} = {f1 + f2}")