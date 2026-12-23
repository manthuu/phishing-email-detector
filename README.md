# PhishLens: Phishing Email Detection Model

A machine learning project that classifies emails as **Phishing** or **Safe**, measures the result honestly, and shows everything in a web interface.

![Home page](screenshots/home.png)
![Analysis and results](screenshots/results.png)

## What it does

- Trains on a public dataset of phishing and legitimate emails (17,522 emails after cleaning)
- Extracts features from the **text** (TF-IDF words and two-word phrases) and from **links and writing style** (raw IP address links, link shorteners, plain `http`, very long links, `@` in links, urgent words, exclamation marks, capital letters)
- Compares three models: Logistic Regression, Naive Bayes and Random Forest
- Reports accuracy, precision, recall, F1 and a confusion matrix
- Web page: paste an email to get a verdict, a confidence score, warning signs and the words that influenced the result

## Results

Models were compared on a separate validation set:

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| **Logistic Regression** (chosen) | 97.83% | 96.02% | 98.27% | 97.13% |
| Naive Bayes | 96.73% | 96.47% | 94.70% | 95.58% |
| Random Forest | 97.26% | 96.05% | 96.64% | 96.34% |

Final score of the chosen model on the untouched test set (2,629 emails):

| Accuracy | Precision | Recall | F1 |
|---|---|---|---|
| 97.53% | 95.99% | 97.45% | 96.72% |

Confusion matrix on the test set:

| | Predicted Safe | Predicted Phishing |
|---|---|---|
| **Actually Safe** | 1,607 | 40 (false alarms) |
| **Actually Phishing** | 25 (missed) | 957 (caught) |

The model caught 957 of 982 phishing emails and raised 40 false alarms on 1,647 safe emails. Test scores are close to validation scores, so the model did not simply memorise the training data.

## Method

1. **Cleaning:** empty emails and duplicates are removed before splitting, so the same email cannot appear in both training and test data
2. **Split:** 70% train (12,265), 15% validation (2,628), 15% test (2,629), stratified so each part has the same phishing share (about 37%)
3. **Model choice:** the best model was picked on the validation set, so the test set stayed unseen until the final score
4. **Why recall matters:** a missed phishing email is more harmful than a false alarm, so recall is reported next to accuracy

## How to run

```
git clone https://github.com/manthuu/phishing-email-detector.git
cd phishing-email-detector
python -m pip install -r requirements.txt
```

Download `Phishing_Email.csv` (see Dataset) into the `data` folder, then run these files in order:

```
python train.py
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Dataset

"Phishing Email Detection" (`Phishing_Email.csv`, 18,650 emails before cleaning, columns `Email Text` and `Email Type`), available on Kaggle and mirrored on Hugging Face. Check the licence on the dataset page. The CSV is not included in this repository because of its size.

## Security decisions

- The app runs on `127.0.0.1` only, and links inside emails are never opened
- Links are shown defanged (`hxxp://example[.]com`) so they cannot be clicked by accident
- All page text is escaped, so a malicious email cannot inject code into the page
- Input length is capped, and the app sends security headers (CSP, X-Frame-Options and more)
- Code scanned with Bandit and pip-audit (see below)

## Security testing

## Security testing

- **Bandit:** scanned 260 lines of code and found no issues.
- **pip-audit:** reported one known vulnerability, in `pillow` 13.0.0 (CVE-2026-137940, medium severity). It affects Pillow's ImageMath divide and modulo functions when a crafted TIFF image is processed. No fixed version was available when I scanned.
  - `pillow` is not a direct dependency. It is installed by `matplotlib`, which this project uses only in `train.py` to save the confusion matrix image.
  - The web app never opens images or uses ImageMath, and the training script only reads a text dataset. So the vulnerable code path cannot be reached.
  - Decision: risk accepted and documented. I will re-run pip-audit and upgrade Pillow when a fix is released.

## Limitations

- **The dataset has built-in quirks.** The words the model links most strongly with *safe* include `enron`, `vince`, `edu`, `university` and `linguistics`, and years such as `2001` and `2002` also rank high. Years like `2004` and `2005` rank high for *phishing*. This suggests the data combines emails from different collections, so part of what the model learns is where an email came from, not only whether it is phishing. Real-world accuracy on brand-new emails is likely lower than 97.5%
- It reads text only. It does not check sender reputation, email headers, attachments or live link reputation
- Phishing changes over time, so the model would need retraining on recent examples
- Educational project, not a replacement for a real email filter

## Future improvements

- Ignore numbers and company names, then retrain and compare the scores
- Test on a second, different phishing dataset to measure real generalisation
- Add email header and sender checks

## What I learned

- A model must be tested on emails it never saw, and I kept a test set locked away until the end
- Accuracy alone can mislead, so I also measured precision and recall and read a confusion matrix
- Looking at the words the model relied on showed me that the dataset had quirks, which taught me to question a high score
- Fixing real problems like Python errors and indentation taught me to read the error message first

## Tools

Python, scikit-learn, pandas, matplotlib, Flask, Bandit, pip-audit, Git and GitHub
