employees = ["Riya", "Aman", "Sara", "Vikram"]
salaries = [55000, 68000, 52000, 75000]
print("\n7. Employee Salaries:")
for emp, sal in zip(employees, salaries):
    print(f"   {emp}: ₹{sal}")