from pathlib import Path
import pandas as pd

base_dir = Path(__file__).resolve().parent
marks_csv = base_dir / "marks.csv"

if not marks_csv.exists():
    marks_csv.write_text(
        "Student,English,Maths\n"
        "Rahul,85,90\n"
        "Priya,92,95\n"
        "Amit,78,80\n"
        "Anjali,88,95\n",
        encoding="utf-8"
    )

marks_df = pd.read_csv(marks_csv)

maths_average = marks_df["Maths"].mean()
print(f"3. Average Maths marks: {maths_average:.2f}")

topper_index = marks_df["Maths"].idxmax()
topper_row = marks_df.loc[topper_index]
print("   Topper in Maths (using .idxmax()):")
print(f"   Student: {topper_row['Student']} | Maths Marks: {topper_row['Maths']} | English Marks: {topper_row['English']}")