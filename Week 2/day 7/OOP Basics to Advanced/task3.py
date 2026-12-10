class Circle:
    def __init__(self, radius):
        self.radius = radius

    @property
    def area(self):
        return math.pi * (self.radius ** 2)

    @property
    def circumference(self):
        return 2 * math.pi * self.radius

circle = Circle(7)
print("\n3. Circle Properties (radius = 7):")
print(f"   Area: {circle.area:.2f}")
print(f"   Circumference: {circle.circumference:.2f}")