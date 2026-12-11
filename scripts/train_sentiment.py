"""Step 3 – train TF-IDF + LogisticRegression sentiment model on review_sample (grouped split by business).
Usage: python scripts/train_sentiment.py --sample review_sample.parquet"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import joblib, pandas as pd, numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import classification_report, confusion_matrix
from yelp_dss.sentiment import star_to_label
from yelp_dss.config import MODELS

ap = argparse.ArgumentParser(); ap.add_argument("--sample", required=True)
ap.add_argument("--max-features", type=int, default=20000); a = ap.parse_args()
d = pd.read_parquet(a.sample, columns=["business_id", "stars", "text"]).dropna()
y = star_to_label(d.stars)
tr, te = next(GroupShuffleSplit(1, test_size=0.2, random_state=42).split(d, y, d.business_id))
vec = TfidfVectorizer(max_features=a.max_features, ngram_range=(1, 2), min_df=3, sublinear_tf=True, stop_words="english")
Xtr = vec.fit_transform(d.text.iloc[tr]); Xte = vec.transform(d.text.iloc[te])
clf = LogisticRegression(max_iter=300, C=2.0, class_weight="balanced").fit(Xtr, y[tr])
pred = clf.predict(Xte)
rep = classification_report(y[te], pred, output_dict=True)
MODELS.mkdir(exist_ok=True)
joblib.dump({"vectorizer": vec, "model": clf}, MODELS / "sentiment_tfidf_logreg.joblib", compress=3)
labels = list(clf.classes_)
card = {"n_train": int(len(tr)), "n_test": int(len(te)), "split": "GroupShuffleSplit by business_id (no leakage)",
        "accuracy": rep["accuracy"], "macro_f1": rep["macro avg"]["f1-score"],
        "per_class": {k: rep[k] for k in labels}, "labels": labels,
        "confusion_matrix": confusion_matrix(y[te], pred, labels=labels).tolist(),
        "class_weight": "balanced", "note": "Labels derived from stars (<=2 neg, 3 neu, >=4 pos): weak supervision."}
(MODELS / "sentiment_model_card.json").write_text(json.dumps(card, indent=2))
print(json.dumps({k: card[k] for k in ["accuracy", "macro_f1", "n_test"]}, indent=2))
