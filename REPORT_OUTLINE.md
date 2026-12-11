# Report Outline — Student Result Prediction

স্যারের নির্দেশনা অনুযায়ী রিপোর্ট সুন্দর করে লিখতে হবে। নিচের স্ট্রাকচারটা ফলো করলেই হবে।

## 1. Introduction
- রেজাল্ট আগে থেকে জানা গেলে স্টুডেন্ট দুর্বল জায়গায় আগেই কাজ করতে পারে।
- এই প্রজেক্টের উদ্দেশ্য: পড়ার ঘণ্টা, উপস্থিতি, মিডটার্ম আর অ্যাসাইনমেন্ট দিয়ে ফাইনাল মার্কস predict করা।

## 2. Objectives
- স্টুডেন্টের ফাইনাল মার্কস predict করা।
- কোন বিষয়টা (input) রেজাল্টে বেশি প্রভাব ফেলে, সেটা বের করা।
- HTML ফ্রন্টএন্ডসহ একটা সহজ ওয়েব অ্যাপ বানানো।

## 3. Dataset
- ১২০ জন স্টুডেন্টের ডেটা।
- ৪টা input: study_hours, attendance, midterm, assignment।
- ১টা output: final_marks।
- টেবিলে প্রথম ১০টা রো দেখাবে।

## 4. Methodology
- Step 1: pandas দিয়ে CSV পড়া।
- Step 2: train_test_split — ৮০% ট্রেইন, ২০% টেস্ট।
- Step 3: Linear Regression মডেল ট্রেইন করা।
- Step 4: R² আর MAE দিয়ে যাচাই করা।
- Step 5: Flask + HTML দিয়ে ফ্রন্টএন্ড বানানো।
- একটা flowchart দিলে ভালো দেখাবে।

## 5. Result
- R² Score: 0.7524
- MAE: 4.79 মার্কস
- Coefficient টেবিল:
  - study_hours: 1.939
  - attendance: 0.194
  - midterm: 0.374
  - assignment: 0.205
  - Intercept: 7.626
- উদাহরণ: (5, 85, 70, 80) → 76.3, Grade A
- উদাহরণ: (2, 60, 45, 50) → 50.2, Grade C+
- ওয়েব অ্যাপের স্ক্রিনশট দেবে।

## 6. Conclusion
- সহজ ৪টা তথ্য দিয়েই মোটামুটি ভালোভাবে ফাইনাল মার্কস আন্দাজ করা যায়।
- ভবিষ্যতে আরও ডেটা আর আরও feature (যেমন আগের সেমিস্টারের CGPA) যোগ করলে আরও ভালো হবে।

## 7. References
- scikit-learn documentation
- pandas documentation
- Flask documentation
