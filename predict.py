"""
Command line prediction (DIU marking, total 100)
-------------------------------------------------
Usage:
  python predict.py 5 6 6 4 18 10
  Order: study_hours attendance presentation assignment midterm quiz
  Output: predicted final (out of 40), known marks (out of 60),
  total (out of 100), grade.
"""
import sys

import joblib

FEATURES = ["study_hours", "attendance", "presentation", "assignment", "midterm", "quiz"]


def grade(total):
    if total >= 80:
        return "A+"
    if total >= 75:
        return "A"
    if total >= 70:
        return "A-"
    if total >= 65:
        return "B+"
    if total >= 60:
        return "B"
    if total >= 55:
        return "B-"
    if total >= 50:
        return "C+"
    if total >= 45:
        return "C"
    if total >= 40:
        return "D"
    return "F"


if __name__ == "__main__":
    if len(sys.argv) != 7:
        print("Usage: python predict.py <study_hours> <attendance> <presentation> <assignment> <midterm> <quiz>")
        print("Example: python predict.py 5 6 6 4 18 10")
        sys.exit(1)
    vals = [float(x) for x in sys.argv[1:7]]
    model = joblib.load("model.pkl")
    final = float(model.predict([vals])[0])
    final = max(0, min(40, final))
    known = sum(vals[1:])
    total = known + final
    print(f"Predicted Final Marks: {final:.1f} / 40")
    print(f"Known marks (attendance+presentation+assignment+midterm+quiz): {known:.1f} / 60")
    print(f"Total Course Marks: {total:.1f} / 100")
    print(f"Grade: {grade(total)}")
    print(f"Result: {'Pass' if total >= 40 else 'Fail'}")
