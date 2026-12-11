"""
Student Result Prediction - Dataset (DIU marking, total 100)
--------------------------------------------------------------
Known before the final exam (max 60):
  study_hours  : 0 - 10 hours per day (predictor, not a mark)
  attendance   : 0 - 7 marks
  presentation : 0 - 8 marks
  assignment   : 0 - 5 marks
  midterm      : 0 - 25 marks
  quiz         : 0 - 15 marks
To predict:
  final_marks  : 0 - 40 marks (final exam)
Total course marks = 7 + 8 + 5 + 25 + 15 + final = out of 100.
"""
import numpy as np
import pandas as pd

np.random.seed(42)
n = 120

study_hours = np.random.uniform(0, 10, n).round(1)
attendance = np.random.uniform(3, 7, n).round(1)
presentation = np.random.uniform(3, 8, n).round(1)
assignment = np.random.uniform(2, 5, n).round(1)
midterm = np.random.uniform(8, 25, n).round(1)
quiz = np.random.uniform(5, 15, n).round(1)

noise = np.random.normal(0, 3, n)
final_marks = (
    2
    + 1.0 * study_hours
    + 0.5 * midterm
    + 0.4 * quiz
    + 0.3 * attendance
    + 0.3 * presentation
    + 0.2 * assignment
    + noise
)
final_marks = np.clip(final_marks, 0, 40).round(1)

df = pd.DataFrame({
    "study_hours": study_hours,
    "attendance": attendance,
    "presentation": presentation,
    "assignment": assignment,
    "midterm": midterm,
    "quiz": quiz,
    "final_marks": final_marks,
})
df["total_marks"] = (
    df["attendance"] + df["presentation"] + df["assignment"]
    + df["midterm"] + df["quiz"] + df["final_marks"]
).round(1)

df.to_csv("dataset.csv", index=False)
print("dataset.csv তৈরি হয়েছে!")
print(df.head(10).to_string(index=False))
print(f"\nমোট স্টুডেন্ট: {len(df)} জন")
print(f"ফাইনাল মার্কসের গড় (৪০-এর মধ্যে): {df['final_marks'].mean():.2f}")
print(f"মোট মার্কসের গড় (১০০-এর মধ্যে): {df['total_marks'].mean():.2f}")
