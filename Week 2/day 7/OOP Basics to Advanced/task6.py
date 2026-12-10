class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def __eq__(self, other):
        if not isinstance(other, Rectangle):
            return NotImplemented
        return self.area() == other.area()

rect1 = Rectangle(4, 6)  # Area = 24
rect2 = Rectangle(3, 8)  # Area = 24
rect3 = Rectangle(5, 5)  # Area = 25

print("\n6. Rectangle Equality by Area:")
print("   rect1 (4x6) == rect2 (3x8):", rect1 == rect2)
print("   rect1 (4x6) == rect3 (5x5):", rect1 == rect3)