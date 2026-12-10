class Car:
    def __init__(self, brand, model, year):
        self.brand = brand
        self.model = model
        self.year = year

    def display_info(self):
        print(f"   Car: {self.year} {self.brand} {self.model}")

car1 = Car("Toyota", "Camry", 2024)
car2 = Car("Tata", "Nexon EV", 2025)
car3 = Car("Hyundai", "i20", 2023)

print("1. Car Details:")
car1.display_info()
car2.display_info()
car3.display_info()