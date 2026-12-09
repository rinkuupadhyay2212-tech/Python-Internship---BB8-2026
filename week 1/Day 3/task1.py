student_marks = {
    "Riya": 88,
    "Aman": 64,
    "Sara": 92,
    "Kabir": 75,
    "Neha": 81
}
top_students = {name: marks for name, marks in student_marks.items() if marks > 75}