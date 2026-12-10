class Employee:
    def __init__(self, name, base_salary=30000):
        self.name = name
        self.base_salary = base_salary

    def calculate_salary(self):
        return self.base_salary

class Developer(Employee):
    def __init__(self, name, base_salary=30000, coding_bonus=10000):
        super().__init__(name, base_salary)
        self.coding_bonus = coding_bonus

    def calculate_salary(self):
        return super().calculate_salary() + self.coding_bonus

class Designer(Employee):
    def __init__(self, name, base_salary=30000, design_bonus=7000):
        super().__init__(name, base_salary)
        self.design_bonus = design_bonus

    def calculate_salary(self):
        return super().calculate_salary() + self.design_bonus

dev = Developer("Aman")
des = Designer("Riya")
print("\n2. Employee Salary with Bonus:")
print(f"   {dev.name} (Developer) Salary: ₹{dev.calculate_salary()}")
print(f"   {des.name} (Designer) Salary: ₹{des.calculate_salary()}")