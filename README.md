# Student Result Prediction — AI Lab Project

সহজ Machine Learning প্রজেক্ট। ৪টা সহজ input দিয়ে ফাইনাল পরীক্ষার মার্কস predict করে।

## কী predict করে?
- **Input:** Study Hours, Attendance %, Midterm Marks, Assignment Marks
- **Output:** Predicted Final Marks + Grade (A+, A, B...) + Pass/Fail

## আসল রেজাল্ট (টেস্ট করা)
- ডেটা: ১২০ জন স্টুডেন্ট
- মডেল: Linear Regression
- Train: ৯৬ জন, Test: ২৪ জন
- **R² Score: 0.7524**
- **MAE: 4.79 মার্কস** (গড়ে প্রায় ৫ মার্কস ভুল হয়)

উদাহরণ:
- ৫ ঘণ্টা পড়া, ৮৫% উপস্থিতি, মিডটার্ম ৭০, অ্যাসাইনমেন্ট ৮০ → **৭৬.৩, Grade A, Pass**
- ২ ঘণ্টা পড়া, ৬০% উপস্থিতি, মিডটার্ম ৪৫, অ্যাসাইনমেন্ট ৫০ → **৫০.২, Grade C+, Pass**

## ফাইলগুলো কী কী?

| ফাইল | কাজ |
|---|---|
| `create_dataset.py` | `dataset.csv` তৈরি করে (১২০ জন স্টুডেন্টের ডেটা) |
| `dataset.csv` | ডেটা — Excel-এ খুলে নিজের ডেটাও বসাতে পারবে |
| `train.py` | মডেল ট্রেইন করে, R² আর MAE দেখায়, `model.pkl` সেভ করে |
| `predict.py` | কমান্ড লাইন থেকে প্রেডিকশন: `python predict.py 5 85 70 80` |
| `app.py` | Flask ওয়েব অ্যাপ — HTML ফর্ম থেকে প্রেডিকশন |
| `templates/index.html` | ফ্রন্টএন্ড (HTML ফর্ম) |
| `model.pkl` | ট্রেইন করা মডেল |
| `requirements.txt` | লাগবে এমন লাইব্রেরিগুলো |

## চালানো (৩ ধাপ)

```bash
# ১. লাইব্রেরি ইনস্টল
pip install -r requirements.txt

# ২. ডেটা + মডেল তৈরি (প্রথমবার)
python create_dataset.py
python train.py

# ৩. ওয়েব অ্যাপ চালানো
python app.py
# ব্রাউজারে যাও: http://127.0.0.1:5000
```

কমান্ড লাইনে দ্রুত টেস্ট:
```bash
python predict.py 5 85 70 80
```

## ব্যবহৃত Python লাইব্রেরি
- **pandas** — CSV ডেটা পড়া
- **numpy** — ডেটা তৈরি করা
- **scikit-learn** — train_test_split, LinearRegression, R², MAE
- **joblib** — মডেল সেভ/লোড করা
- **Flask** — HTML ফ্রন্টএন্ডের সাথে মডেল যুক্ত করা

## ভাইভায় কী বলবে? (৫ লাইনে)
1. "আমার প্রজেক্টে ৪টা input — পড়ার ঘণ্টা, উপস্থিতি, মিডটার্ম আর অ্যাসাইনমেন্ট — দিয়ে ফাইনাল মার্কস predict করি।"
2. "ডেটা ১২০ জন স্টুডেন্টের, ৮০% দিয়ে ট্রেইন করেছি, ২০% দিয়ে টেস্ট করেছি।"
3. "মডেল Linear Regression, কারণ এটা সহজ আর বোঝানো যায় — প্রতিটা input-এর একটা ওজন (coefficient) থাকে।"
4. "টেস্টে R² 0.75 আর গড় ভুল (MAE) ৪.৭৯ মার্কস পেয়েছি।"
5. "Flask দিয়ে HTML ফর্ম বানিয়েছি, ফর্মে মান দিলেই মডেল predict করে গ্রেডসহ দেখায়।"

## নিজের ডেটা দিতে চাইলে
`dataset.csv` Excel-এ খুলে নিজের ক্লাসের আসল ডেটা বসাও — কলামের নাম একই রাখতে হবে। তারপর আবার `python train.py` চালালেই নতুন মডেল তৈরি হবে।
