from pathlib import Path
import json

import joblib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MaxAbsScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import precision_recall_fscore_support

from features import FEATURE_NAMES, features_frame
from split import get_splits


def make_prep():
    return ColumnTransformer([
        ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2), min_df=3,
                                  stop_words="english", sublinear_tf=True), "text"),
        ("style", MaxAbsScaler(), FEATURE_NAMES),
    ])
def scores(y_true, y_pred):
    p, r, f, _ = precision_recall_fscore_support(
        y_true, y_pred, average="binary", zero_division=0
    )
    return {"accuracy": accuracy_score(y_true, y_pred),
            "precision": p, "recall": r, "f1": f}


def save_matrix(cm, path):
    Path(path).parent.mkdir(exist_ok=True)
    cmap = LinearSegmentedColormap.from_list("glass", ["#10152b", "#6c5ce7", "#ff5fd2"])
    fig, ax = plt.subplots(figsize=(5, 4.4), facecolor="#0b1020")
    ax.set_facecolor("#0b1020")
    ConfusionMatrixDisplay(cm, display_labels=["Safe", "Phishing"]).plot(
        ax=ax, cmap=cmap, colorbar=False, values_format="d"
    )
    ax.set_title("Confusion matrix (test set)", color="white")
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    for t in ax.texts:
        t.set_color("white")
        t.set_fontsize(16)
    fig.tight_layout()
    fig.savefig(path, dpi=140, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    train, val, test = get_splits()
    X_train = features_frame(train["text"])
    X_val = features_frame(val["text"])
    y_train, y_val = train["label"], val["label"]

    candidates = {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "Naive Bayes": MultinomialNB(),
        "Random Forest": RandomForestClassifier(
            n_estimators=100, min_samples_leaf=2, n_jobs=-1, random_state=42
        ),
    }
    fitted = {}
    results = []
    for name, clf in candidates.items():
        model = Pipeline([("prep", make_prep()), ("clf", clf)])
        model.fit(X_train, y_train)
        fitted[name] = model
        row = {"name": name, **scores(y_val, model.predict(X_val))}
        results.append(row)
        print(f"{name:20s} accuracy={row['accuracy']:.4f} precision={row['precision']:.4f} "
              f"recall={row['recall']:.4f} f1={row['f1']:.4f}")

    best = max(results, key=lambda r: (r["f1"], r["recall"]))
    print("\nBest model:", best["name"])




    X_test = features_frame(test["text"])
    y_test = test["label"]
    final = fitted[best["name"]]
    pred = final.predict(X_test)
    test_scores = scores(y_test, pred)
    cm = confusion_matrix(y_test, pred)

    print("\nFINAL TEST RESULTS for", best["name"])
    for key, value in test_scores.items():
        print(f"{key:10s} {value:.4f}")
    print("Confusion matrix [[safe ok, false alarms], [missed phishing, caught phishing]]")
    print(cm)
    save_matrix(cm, "static/confusion_matrix.png")




    lr = fitted["Logistic Regression"]
    names = lr.named_steps["prep"].get_feature_names_out()
    coefs = lr.named_steps["clf"].coef_[0]
    words = sorted((c, n[7:]) for c, n in zip(coefs, names) if n.startswith("tfidf__"))
    top_phishing = [w for _, w in words[::-1][:12]]
    top_safe = [w for _, w in words[:12]]
    print("\nTop phishing words:", top_phishing)
    print("Top safe words:", top_safe)

    all_labels = [train["label"], val["label"], test["label"]]
    metrics = {
        "dataset": {"source": "Phishing_Email.csv",
                    "total": len(train) + len(val) + len(test),
                    "phishing": int(sum(l.sum() for l in all_labels)),
                    "safe": int(sum((l == 0).sum() for l in all_labels))},
        "split": {"train": len(train), "val": len(val), "test": len(test)},
        "models": results,
        "best": best["name"],
        "test": {**test_scores, "confusion": cm.tolist(), "n": len(y_test)},
        "top_phishing_words": top_phishing,
        "top_safe_words": top_safe,
    }
    Path("models").mkdir(exist_ok=True)
    Path("results").mkdir(exist_ok=True)
    joblib.dump({"model": final, "explainer": lr, "best": best["name"]},
                "models/phish_model.joblib")
    Path("results/metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print("\nSaved model and results")