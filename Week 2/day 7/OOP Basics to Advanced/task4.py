class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.__salary = salary

    def get_salary(self):
        return self.__salary

    def set_salary(self, new_salary):
        if new_salary > self.__salary:
            self.__salary = new_salary
            print(f"   Salary updated to ₹{self.__salary}")
        else:
            print(f"   Salary not updated: New salary (₹{new_salary}) must be higher than current salary (₹{self.__salary}).")

emp = Employee("Rinku", 40000)
print("\n4. Employee Salary Control:")
print("   Initial Salary:", emp.get_salary())
emp.set_salary(48000)  # Valid increase
emp.set_salary(42000)  # Invalid attempt to decrease