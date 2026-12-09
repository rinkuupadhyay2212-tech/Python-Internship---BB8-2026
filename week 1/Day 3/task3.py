numbers = [14, 72, 35, 14, 88, 91, 35, 42, 60, 72, 19, 88, 5, 60, 27]
unique_numbers = []
for num in numbers:
    if num not in unique_numbers:
        unique_numbers.append(num)
print("\n3. Unique numbers (order preserved):", unique_numbers)