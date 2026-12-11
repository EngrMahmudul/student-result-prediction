"""
Student Result Prediction - Model training (DIU marking)
---------------------------------------------------------
Features (known before final): study_hours, attendance (7),
presentation (8), assignment (5), midterm (25), quiz (15).
Target: final_marks (0 - 40). Total = known marks + final, out of 100.
Model: Linear Regression. Libraries: pandas, scikit-learn, joblib.
"""
import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

FEATURES = ["study_hours", "attendance", "presentation", "assignment", "midterm", "quiz"]

df = pd.read_csv("dataset.csv")
print(f"মোট ডেটা: {len(df)} জন স্টুডেন্ট")

X = df[FEATURES]
y = df["final_marks"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)
print(f"ট্রেইন: {len(X_train)} জন, টেস্ট: {len(X_test)} জন")

model = LinearRegression()
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print(f"\nR2 Score: {r2_score(y_test, y_pred):.4f}")
print(f"MAE (গড় ভুল): {mean_absolute_error(y_test, y_pred):.2f} মার্কস (৪০-এর মধ্যে)")
print("\nকোন input-এর ওজন কত (coefficient):")
for name, coef in zip(X.columns, model.coef_):
    print(f"  {name}: {coef:.3f}")
print(f"Intercept: {model.intercept_:.3f}")

joblib.dump(model, "model.pkl")
print("\nmodel.pkl সেভ হয়েছে!")

example = [[5, 6, 6, 4, 18, 10]]
pred = float(model.predict(example)[0])
known = 6 + 6 + 4 + 18 + 10
print(f"\nউদাহরণ: study 5h, attendance 6, presentation 6, assignment 4, midterm 18, quiz 10")
print(f"Predicted Final: {pred:.1f} / 40, Total: {known + pred:.1f} / 100")
