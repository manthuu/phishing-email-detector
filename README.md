# PhishLens – AI-Based Phishing Email Detector

<p align="center">

**Spot phishing before it spots you.**

A machine learning-powered web application that analyzes email content, identifies potential phishing attempts, and explains suspicious patterns.

[🌐 Live Demo](https://phishlens-s5n0.onrender.com/) · [💻 GitHub Repository](https://github.com/manthuu/phishing-email-detector)

</p>

---

## Overview

PhishLens is a web-based phishing email detection system built using Python and Machine Learning. It classifies emails as **Safe** or **Phishing** by analyzing email text, suspicious wording, and URL-related characteristics.

The application also provides confidence scores and explanations to help users understand the classification.

## Key Features

- **Email Classification:** Detects phishing and legitimate emails.
- **Confidence Scoring:** Displays the model's prediction confidence.
- **Explainable Detection:** Highlights words and patterns influencing predictions.
- **URL Analysis:** Extracts suspicious URLs without opening them.
- **Interactive Interface:** Simple web interface built using Flask.
- **Model Evaluation:** Displays performance metrics and confusion matrix.

## Model Performance

Evaluated on 2,629 emails not used during model training.

| Metric | Score |
|---|---:|
| Accuracy | 97.5% |
| Precision | 96.0% |
| Recall | 97.5% |
| F1 Score | 96.7% |

**Selected model:** Logistic Regression

**Validation comparison:**

| Model | Accuracy | Recall | F1 Score |
|---|---:|---:|---:|
| Logistic Regression | 97.8% | 98.3% | 97.1% |
| Naive Bayes | 96.7% | 94.7% | 95.6% |
| Random Forest | 97.3% | 96.6% | 96.3% |

## Technology Stack

- Python
- Flask
- Scikit-learn
- Pandas
- TF-IDF Vectorization
- Logistic Regression
- HTML, CSS and JavaScript
- Gunicorn
- Render

## How It Works

1. **Data Preparation:** Loads and cleans labelled email data.
2. **Feature Extraction:** Converts email text into numerical TF-IDF features and extracts URL-related indicators.
3. **Model Training:** Evaluates multiple machine learning algorithms and selects the best-performing model.
4. **Prediction:** Classifies submitted email text as Safe or Phishing.
5. **Explanation:** Displays confidence scores, contributing words, and extracted URLs.

## Project Structure

```text
phishing-email-detector/
│
├── data/
│   └── Phishing_Email.csv
│
├── models/
│   └── phish_model.joblib
│
├── results/
│   └── metrics.json
│
├── screenshots/
│   ├── result_1.png
│   ├── result_2.png
│   └── result_3.png
│
├── static/
│   ├── app.js
│   ├── style.css
│   └── confusion_matrix.png
│
├── templates/
│   └── index.html
│
├── app.py
├── explore.py
├── features.py
├── prepare.py
├── split.py
├── train.py
├── requirements.txt
└── README.md
```

## Installation and Setup

**1. Clone the repository**

```bash
git clone https://github.com/manthuu/phishing-email-detector.git
```

**2. Navigate to the project directory**

```bash
cd phishing-email-detector
```

**3. Create a virtual environment**

```bash
python -m venv venv
```

**4. Activate the environment**

Windows