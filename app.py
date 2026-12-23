"""Web page for the phishing detector. Runs on your own computer only."""
import json
import os
from pathlib import Path

import joblib
from flask import Flask, render_template, request

from features import MAX_CHARS, defang, extract_urls, features_frame, reasons

app = Flask(__name__)
BUNDLE = joblib.load("models/phish_model.joblib") if Path("models/phish_model.joblib").exists() else None
METRICS = json.loads(Path("results/metrics.json").read_text("utf-8")) if Path("results/metrics.json").exists() else None


@app.after_request
def add_security_headers(response):
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


def analyze(text):
    """Classify one email. The text is only read, links are never opened."""
    frame = features_frame([text])
    p_phish = float(BUNDLE["model"].predict_proba(frame)[0][1])
    is_phish = p_phish >= 0.5

    explainer = BUNDLE["explainer"]
    prep = explainer.named_steps["prep"]
    row = prep.transform(frame)
    row = row.toarray()[0] if hasattr(row, "toarray") else row[0]
    contrib = row * explainer.named_steps["clf"].coef_[0]
    names = prep.get_feature_names_out()
    scored = sorted((c, n[7:]) for c, n in zip(contrib, names) if n.startswith("tfidf__") and c != 0)
    return {
        "label": "Phishing" if is_phish else "Safe",
        "is_phish": is_phish,
        "confidence": round(max(p_phish, 1 - p_phish) * 100, 1),
        "reasons": reasons(frame.iloc[0]),
        "phish_words": [w for c, w in scored[::-1][:6] if c > 0],
        "safe_words": [w for c, w in scored[:4] if c < 0],
        "links": [defang(u) for u in extract_urls(text)[:10]],
    }


@app.route("/", methods=["GET", "POST"])
def index():
    result, error, text = None, None, ""
    if request.method == "POST":
        text = request.form.get("email", "").strip()
        if BUNDLE is None:
            error = "The model is not trained yet. Run python train.py first."
        elif not text:
            error = "Paste an email first."
        else:
            result = analyze(text[:MAX_CHARS])
    return render_template("index.html", result=result, error=error, text=text,
                           metrics=METRICS, ready=BUNDLE is not None)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
