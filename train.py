"""
Student Result Prediction - মডেল ট্রেইন করার ফাইল
--------------------------------------------------
ব্যবহৃত লাইব্রেরি:
  pandas       : CSV ডেটা পড়া
  scikit-learn : train_test_split, LinearRegression, metrics

মডেল: Linear Regression (সবচেয়ে সহজ, ভাইভায় বোঝানো সহজ)
কাজ: study_hours, attendance, midterm, assignment দিয়ে final_marks predict করা
"""
import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

# ১. ডেটা পড়া
df = pd.read_csv("dataset.csv")
print(f"মোট ডেটা: {len(df)} জন স্টুডেন্ট")

# ২. Input (X) আর Output (y) আলাদা করা
X = df[["study_hours", "attendance", "midterm", "assignment"]]
y = df["final_marks"]

# ৩. ৮০% দিয়ে ট্রেইন, ২০% দিয়ে টেস্ট
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)
print(f"ট্রেইন: {len(X_train)} জন, টেস্ট: {len(X_test)} জন")

# ৪. মডেল তৈরি + ট্রেইন
model = LinearRegression()
model.fit(X_train, y_train)

# ৫. টেস্ট ডেটায় যাচাই
y_pred = model.predict(X_test)
print(f"\nR2 Score: {r2_score(y_test, y_pred):.4f}")
print(f"MAE (গড় ভুল): {mean_absolute_error(y_test, y_pred):.2f} মার্কস")
print("\nকোন input-এর ওজন কত (coefficient):")
for name, coef in zip(X.columns, model.coef_):
    print(f"  {name}: {coef:.3f}")
print(f"Intercept: {model.intercept_:.3f}")

# ৬. মডেল সেভ করা (app.py এটা ব্যবহার করবে)
joblib.dump(model, "model.pkl")
print("\nmodel.pkl সেভ হয়েছে!")

# ৭. একটা উদাহরণ প্রেডিকশন
example = [[5, 85, 70, 80]]  # ৫ ঘণ্টা পড়া, ৮৫% উপস্থিতি, মিডটার্ম ৭০, অ্যাসাইনমেন্ট ৮০
print(f"\nউদাহরণ: {example[0]} -> Predicted Final Marks: {model.predict(example)[0]:.1f}")
