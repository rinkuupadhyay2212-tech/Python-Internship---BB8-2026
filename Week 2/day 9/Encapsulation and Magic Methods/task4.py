class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __str__(self):
        return f"({self.x}, {self.y})"

p1 = Point(3, 4)
p2 = Point(3, 4)
p3 = Point(3, 5)
print("\n4. Point (__eq__ & __str__):")
print("   p1:", p1, "| p2:", p2, "| p3:", p3)
print("   p1 == p2:", p1 == p2)
print("   p1 == p3:", p1 == p3)