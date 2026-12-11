"""
Student Result Prediction - Flask web app
------------------------------------------
Single prediction: fill the form, get final marks + grade.
Upload prediction: upload a CSV / Excel file with student rows,
the app reads it, retrains on it when final marks are present,
saves the rows in the free database, and predicts for every row.

File columns needed:
  study_hours, attendance, midterm, assignment
  final_marks is optional for prediction, required for retraining.

Google Drive: share a CSV file with "Anyone with the link",
paste that link in the upload form, and the app fetches it
the same way as an uploaded file.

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
FEATURES = ["study_hours", "attendance", "midterm", "assignment"]

model = joblib.load(MODEL_PATH)
MODEL_INFO = {"rows": 120, "r2": 0.7524, "mae": 4.79, "source": "Default dataset"}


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


def predict_row(row):
    marks = float(model.predict([[row[f] for f in FEATURES]])[0])
    return max(0, min(100, marks))


def read_student_file(file_storage=None, drive_link=""):
    """Read CSV / Excel from an upload or a public Google Drive link."""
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


def retrain(df):
    """Retrain on uploaded data that has final_marks. Returns metrics."""
    global model
    X = df[FEATURES]
    y = df["final_marks"]
    if len(df) < 10:
        model.fit(X, y)
        return {"r2": None, "mae": None, "rows": len(df)}
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    new_model = LinearRegression()
    new_model.fit(X_train, y_train)
    pred = new_model.predict(X_test)
    model = new_model
    joblib.dump(model, MODEL_PATH) if os.access(os.path.dirname(MODEL_PATH) or ".", os.W_OK) else joblib.dump(model, "/tmp/model.pkl")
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
        marks = predict_row(vals)
        result = {
            "marks": round(marks, 1),
            "grade": grade(marks),
            "status": "Pass" if marks >= 40 else "Fail",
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
                MODEL_INFO.update(
                    {"rows": metrics["rows"], "source": "Uploaded dataset"}
                )
                if metrics["r2"] is not None:
                    MODEL_INFO.update({"r2": metrics["r2"], "mae": metrics["mae"]})
            rows = []
            for _, r in df.iterrows():
                marks = predict_row({f: float(r[f]) for f in FEATURES})
                rows.append(
                    {
                        "study_hours": float(r["study_hours"]),
                        "attendance": float(r["attendance"]),
                        "midterm": float(r["midterm"]),
                        "assignment": float(r["assignment"]),
                        "final_marks": float(r["final_marks"]) if has_final and pd.notna(r["final_marks"]) else None,
                        "predicted_marks": round(marks, 1),
                        "grade": grade(marks),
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
        except Exception as e:  # show a plain message, keep the app running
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
