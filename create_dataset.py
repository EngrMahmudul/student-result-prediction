"""
Student Result Prediction - Dataset তৈরি করার ফাইল
---------------------------------------------------
এই ফাইলটা শুধু একবার চালালেই dataset.csv তৈরি হবে।

কলামগুলো (সবগুলোই সহজ, নিজে ডেটা দিলেও এই ৪টাই লাগবে):
  study_hours : দিনে কত ঘণ্টা পড়ে (0 - 10)
  attendance  : ক্লাসে উপস্থিতি % (50 - 100)
  midterm     : মিডটার্ম মার্কস (0 - 100)
  assignment  : অ্যাসাইনমেন্ট মার্কস (0 - 100)
  final_marks : ফাইনাল পরীক্ষার মার্কস (0 - 100) <- এটাই predict করবো
"""
import numpy as np
import pandas as pd

np.random.seed(42)  # একই ডেটা যেন বারবার আসে, তাই seed fixed

n = 120  # ১২০ জন স্টুডেন্টের ডেটা

study_hours = np.random.uniform(0, 10, n).round(1)
attendance = np.random.uniform(50, 100, n).round(1)
midterm = np.random.uniform(30, 95, n).round(1)
assignment = np.random.uniform(40, 100, n).round(1)

# ফাইনাল মার্কসের একটা সহজ হিসাব + একটু random noise
noise = np.random.normal(0, 5, n)
final_marks = (
    5
    + 2.0 * study_hours
    + 0.25 * attendance
    + 0.35 * midterm
    + 0.20 * assignment
    + noise
)
final_marks = np.clip(final_marks, 0, 100).round(1)

df = pd.DataFrame({
    "study_hours": study_hours,
    "attendance": attendance,
    "midterm": midterm,
    "assignment": assignment,
    "final_marks": final_marks,
})

df.to_csv("dataset.csv", index=False)
print("dataset.csv তৈরি হয়েছে!")
print(df.head(10).to_string(index=False))
print(f"\nমোট স্টুডেন্ট: {len(df)} জন")
print(f"ফাইনাল মার্কসের গড়: {df['final_marks'].mean():.2f}")
