"""
Student Result Prediction - Flask ওয়েব অ্যাপ
----------------------------------------------
HTML ফর্ম থেকে ৪টা মান নেয়, model.pkl দিয়ে predict করে,
আবার একই পেজে রেজাল্ট দেখায়।

চালানো:
  python app.py
  তারপর ব্রাউজারে: http://127.0.0.1:5000
"""
import os

import joblib
from flask import Flask, render_template, request

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model = joblib.load(os.path.join(BASE_DIR, "model.pkl"))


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


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        study_hours = float(request.form["study_hours"])
        attendance = float(request.form["attendance"])
        midterm = float(request.form["midterm"])
        assignment = float(request.form["assignment"])

        marks = float(model.predict([[study_hours, attendance, midterm, assignment]])[0])
        marks = max(0, min(100, marks))

        result = {
            "marks": round(marks, 1),
            "grade": grade(marks),
            "status": "Pass" if marks >= 40 else "Fail",
            "study_hours": study_hours,
            "attendance": attendance,
            "midterm": midterm,
            "assignment": assignment,
        }
    return render_template("index.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)
