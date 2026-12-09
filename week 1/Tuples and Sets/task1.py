def analyze_marks(marks):
    lowest = min(marks)
    highest = max(marks)
    average = sum(marks) / len(marks)
    return (lowest, highest, average)

student_marks = [78, 92, 65, 88, 95, 71]
low_mark, high_mark, avg_mark = analyze_marks(student_marks)
print("1. Marks Summary -> Lowest:", low_mark, "| Highest:", high_mark, "| Average:", round(avg_mark, 2))