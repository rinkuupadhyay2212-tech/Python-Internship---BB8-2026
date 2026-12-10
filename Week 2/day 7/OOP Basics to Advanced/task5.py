class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError("Temperature cannot be below absolute zero (-273.15°C).")
        self._celsius = value

    @property
    def kelvin(self):
        return self._celsius + 273.15

temp = Temperature(25)
print("\n5. Temperature Conversion:")
print(f"   Celsius: {temp.celsius}°C | Kelvin: {temp.kelvin:.2f} K")
try:
    temp.celsius = -300
except ValueError as err:
    print("   Caught ValueError:", err)