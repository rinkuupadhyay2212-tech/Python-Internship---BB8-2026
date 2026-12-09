students = [("Riya", 88), ("Aman", 95), ("Sara", 72), ("Kabir", 91)]
sorted_students = sorted(students, key=lambda x: x[1], reverse=True)
print("\n5. Students sorted by marks (topper first):", sorted_students)