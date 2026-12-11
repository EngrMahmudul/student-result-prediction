"""
Student Result Prediction - Flask web app (DIU marking, total 100)
-------------------------------------------------------------------
Known before final (max 60): study_hours (0-10, predictor),
attendance (0-7), presentation (0-8), assignment (0-5),
midterm (0-25), quiz (0-15).
Predicted: final exam marks (0-40).
Total course marks = known marks + predicted final, out of 100.
Grade is calculated from the total out of 100.

Upload: CSV / Excel file, or a public Google Drive link.
The app reads it, retrains when final_marks are present,
saves rows in the free database, and predicts for every row.
Run: python app.py, then open http://127.0.0.1:5000
"""
import io
import os
import re

import joblib
import pandas as pd
import requests
from flask import Flask, render_template, request
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

import database

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
FEATURES = ["study_hours", "attendance", "presentation", "assignment", "midterm", "quiz"]
MARKS = {"attendance": 7, "presentation": 8, "assignment": 5, "midterm": 25, "quiz": 15}

model = joblib.load(MODEL_PATH)
MODEL_INFO = {"rows": 120, "r2": 0.5865, "mae": 2.92, "source": "Default dataset"}


def grade(total):
    """Grade from total marks out of 100."""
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


def predict_final(vals):
    marks = float(model.predict([[vals[f] for f in FEATURES]])[0])
    return max(0, min(40, marks))


def total_and_grade(vals, final_marks):
    known = sum(vals[f] for f in FEATURES[1:])
    total = known + final_marks
    return round(known, 1), round(total, 1), grade(total)


def read_student_file(file_storage=None, drive_link=""):
    if drive_link:
        m = re.search(r"/d/([A-Za-z0-9_-]+)", drive_link)
        file_id = m.group(1) if m else drive_link.strip().split("/")[-1]
        url = f"https://drive.google.com/uc?export=download&id={file_id}"
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        data = io.BytesIO(resp.content)
        name = "drive.csv"
    else:
        data = file_storage
        name = file_storage.filename or ""
    if name.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(data)
    return pd.read_csv(data)


def save_model_safe():
    """Save model.pkl; on Vercel the project folder is read-only, use /tmp."""
    try:
        joblib.dump(model, MODEL_PATH)
    except OSError:
        try:
            joblib.dump(model, "/tmp/model.pkl")
        except OSError:
            pass


def retrain(df):
    global model
    X = df[FEATURES]
    y = df["final_marks"]
    if len(df) < 10:
        model.fit(X, y)
        save_model_safe()
        return {"r2": None, "mae": None, "rows": len(df)}
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    new_model = LinearRegression()
    new_model.fit(X_train, y_train)
    pred = new_model.predict(X_test)
    model = new_model
    save_model_safe()
    return {
        "r2": round(float(r2_score(y_test, pred)), 4),
        "mae": round(float(mean_absolute_error(y_test, pred)), 2),
        "rows": len(df),
    }


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST" and "study_hours" in request.form:
        vals = {f: float(request.form[f]) for f in FEATURES}
        final_marks = predict_final(vals)
        known, total, g = total_and_grade(vals, final_marks)
        result = {
            "final_marks": round(final_marks, 1),
            "known": known,
            "marks": total,
            "grade": g,
            "status": "Pass" if total >= 40 else "Fail",
            **vals,
        }
    return render_template(
        "index.html",
        result=result,
        model_info=MODEL_INFO,
        db_kind=database.db_kind(),
        db_rows=database.count_students(),
    )


@app.route("/upload", methods=["GET", "POST"])
def upload():
    upload_result = None
    error = None
    if request.method == "POST":
        try:
            drive_link = (request.form.get("drive_link") or "").strip()
            file_storage = request.files.get("dataset")
            if not drive_link and (not file_storage or not file_storage.filename):
                raise ValueError("Please choose a CSV / Excel file or paste a Google Drive link.")
            df = read_student_file(file_storage, drive_link)
            df.columns = [str(c).strip().lower() for c in df.columns]
            missing = [c for c in FEATURES if c not in df.columns]
            if missing:
                raise ValueError(f"Missing columns: {', '.join(missing)}")
            df = df.dropna(subset=FEATURES).head(5000)
            has_final = "final_marks" in df.columns
            metrics = None
            if has_final:
                metrics = retrain(df)
                MODEL_INFO.update({"rows": metrics["rows"], "source": "Uploaded dataset"})
                if metrics["r2"] is not None:
                    MODEL_INFO.update({"r2": metrics["r2"], "mae": metrics["mae"]})
            rows = []
            for _, r in df.iterrows():
                vals = {f: float(r[f]) for f in FEATURES}
                final_marks = predict_final(vals)
                known, total, g = total_and_grade(vals, final_marks)
                rows.append(
                    {
                        **vals,
                        "final_marks": float(r["final_marks"]) if has_final and pd.notna(r["final_marks"]) else None,
                        "predicted_marks": round(final_marks, 1),
                        "known": known,
                        "total": total,
                        "grade": g,
                    }
                )
            saved = database.save_students(rows, source="upload")
            upload_result = {
                "rows": rows,
                "count": len(rows),
                "metrics": metrics,
                "has_final": has_final,
                "saved": saved,
                "source": "Google Drive" if drive_link else "Uploaded file",
            }
        except Exception as e:
            error = str(e)
    return render_template(
        "upload.html",
        upload_result=upload_result,
        error=error,
        model_info=MODEL_INFO,
        db_kind=database.db_kind(),
        db_rows=database.count_students(),
    )


if __name__ == "__main__":
    app.run(debug=True)
