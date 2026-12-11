"""Sentiment: VADER baseline + TF-IDF/LogReg model with exact linear explanations (XAI)."""
from __future__ import annotations
import re
import numpy as np

LABELS = ["negative", "neutral", "positive"]


def star_to_label(s):
    s = np.asarray(s)
    return np.where(s <= 2, "negative", np.where(s == 3, "neutral", "positive"))


def vader_scores(text: str) -> dict:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    return SentimentIntensityAnalyzer().polarity_scores(text)


def vader_label(compound: float) -> str:
    return "positive" if compound >= 0.05 else "negative" if compound <= -0.05 else "neutral"


def vader_word_contrib(text: str, top: int = 12):
    """Word-level contributions from the VADER lexicon (transparent baseline explanation)."""
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    a = SentimentIntensityAnalyzer()
    out = []
    for w in re.findall(r"[A-Za-z']+", text):
        v = a.lexicon.get(w.lower())
        if v:
            out.append((w.lower(), float(v)))
    agg = {}
    for w, v in out:
        agg[w] = agg.get(w, 0) + v
    return sorted(agg.items(), key=lambda x: -abs(x[1]))[:top]


def explain_linear(pipe, text: str, top: int = 10):
    """Exact per-term contribution = tfidf_value * coefficient for the predicted class
    (valid because the model is linear: logit_c = sum_j x_j * w_cj + b_c)."""
    vec, clf = pipe["vectorizer"], pipe["model"]
    x = vec.transform([text])
    proba = clf.predict_proba(x)[0]
    k = int(np.argmax(proba))
    names = np.array(vec.get_feature_names_out())
    idx = x.nonzero()[1]
    contrib = np.asarray(x[0, idx].todense()).ravel() * clf.coef_[k][idx]
    order = np.argsort(-np.abs(contrib))[:top]
    return {"classes": list(clf.classes_), "proba": proba.tolist(), "pred": clf.classes_[k],
            "terms": [(names[idx[i]], float(contrib[i])) for i in order]}


def global_terms(pipe, top: int = 20):
    vec, clf = pipe["vectorizer"], pipe["model"]
    names = np.array(vec.get_feature_names_out())
    res = {}
    for k, c in enumerate(clf.classes_):
        o = np.argsort(-clf.coef_[k])[:top]
        res[c] = list(zip(names[o], clf.coef_[k][o].astype(float)))
    return res
