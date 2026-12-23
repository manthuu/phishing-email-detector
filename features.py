"""Turn an email into numbers: link and writing-style features."""
import re

import pandas as pd

MAX_CHARS = 20000
URL_RE = re.compile(r"https?://[^\s<>\"')]+|www\.[^\s<>\"')]+", re.I)
IP_RE = re.compile(r"^(?:https?://)?\d{1,3}(?:\.\d{1,3}){3}(?:[:/]|$)", re.I)
SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "cutt.ly")
URGENT = ("urgent", "immediately", "verify", "suspend", "confirm", "password",
          "account", "limited", "expire", "click here", "login", "security alert",
          "act now", "winner", "prize")
FEATURE_NAMES = ["n_urls", "has_ip_url", "n_long_urls", "has_shortener",
                 "n_plain_http", "has_at_in_url", "n_exclaim", "caps_ratio",
                 "n_urgent_words"]


def extract_urls(text):
    return URL_RE.findall(text)


def defang(url):
    """Make a link unclickable, e.g. hxxp://example[.]com"""
    return url.replace("http", "hxxp").replace(".", "[.]")


def url_features(text):
    urls = extract_urls(text)
    low = text.lower()
    letters = [c for c in text if c.isalpha()]
    caps = sum(c.isupper() for c in letters) / max(len(letters), 1)
    return {
        "n_urls": len(urls),
        "has_ip_url": int(any(IP_RE.match(u) for u in urls)),
        "n_long_urls": sum(len(u) > 75 for u in urls),
        "has_shortener": int(any(s in u.lower() for u in urls for s in SHORTENERS)),
        "n_plain_http": sum(u.lower().startswith("http://") for u in urls),
        "has_at_in_url": int(any("@" in u for u in urls)),
        "n_exclaim": text.count("!"),
        "caps_ratio": round(caps, 3),
        "n_urgent_words": sum(low.count(w) for w in URGENT),
    }


def features_frame(texts):
    """Build the table the model expects: the text plus the extra features."""
    rows = []
    for text in texts:
        text = str(text)[:MAX_CHARS]
        rows.append({"text": text, **url_features(text)})
    return pd.DataFrame(rows, columns=["text"] + FEATURE_NAMES)


def reasons(f):
    """Plain-English warning signs found in one email's features."""
    found = []
    if f["has_ip_url"]:
        found.append("A link points to a raw IP address instead of a website name")
    if f["has_shortener"]:
        found.append("A link shortener hides the real destination")
    if f["n_plain_http"]:
        found.append("Links use http:// instead of https://")
    if f["n_long_urls"]:
        found.append("Contains very long links")
    if f["has_at_in_url"]:
        found.append("A link contains an @ symbol, a common trick")
    if f["n_urgent_words"] >= 3:
        found.append("Several urgent or account-related words")
    if f["n_exclaim"] >= 3:
        found.append("Many exclamation marks")
    if f["caps_ratio"] > 0.3:
        found.append("A lot of capital letters")
    return found or ["No strong warning signs in the links or writing style"]
