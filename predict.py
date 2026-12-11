"""
কমান্ড লাইন থেকে প্রেডিকশন করার ফাইল (ল্যাবের মতো সহজ ব্যবহার)
-----------------------------------------------------------------
চালানো:
  python predict.py 5 85 70 80
  মানে: study_hours=5, attendance=85, midterm=70, assignment=80
"""
import sys

import joblib


def grade(marks):
    if marks >= 80:
        return "A+"
    if marks >= 75:
        return "A"
    if marks >= 70:
        return "A-"
    if marks >= 65:
        return "B+"
    if marks >= 60:
        return "B"
    if marks >= 55:
        return "B-"
    if marks >= 50:
        return "C+"
    if marks >= 45:
        return "C"
    if marks >= 40:
        return "D"
    return "F"


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("ব্যবহার: python predict.py <study_hours> <attendance> <midterm> <assignment>")
        print("উদাহরণ: python predict.py 5 85 70 80")
        sys.exit(1)

    study_hours, attendance, midterm, assignment = map(float, sys.argv[1:5])

    model = joblib.load("model.pkl")
    marks = float(model.predict([[study_hours, attendance, midterm, assignment]])[0])
    marks = max(0, min(100, marks))

    print(f"Predicted Final Marks: {marks:.1f}")
    print(f"Grade: {grade(marks)}")
    print(f"Result: {'Pass' if marks >= 40 else 'Fail'}")
