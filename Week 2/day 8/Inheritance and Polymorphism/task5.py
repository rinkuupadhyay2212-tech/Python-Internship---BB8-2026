class Vehicle:
    def __init__(self, brand):
        self.brand = brand

class Car(Vehicle):
    def __init__(self, brand, model):
        super().__init__(brand)
        self.model = model

class SportsCar(Car):
    def __init__(self, brand, model, top_speed):
        super().__init__(brand, model)
        self.top_speed = top_speed

    def show_details(self):
        print(f"   SportsCar -> Brand: {self.brand}, Model: {self.model}, Top Speed: {self.top_speed} km/h")

sports_car = SportsCar("Porsche", "911 GT3", 318)
print("\n5. Multi-Level Inheritance:")
sports_car.show_details()