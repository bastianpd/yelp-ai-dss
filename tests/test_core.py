import numpy as np, pandas as pd
from yelp_dss import stats as S
from yelp_dss.clean import clean_business
from yelp_dss.marts import build_all
from yelp_dss import reviews as R
from yelp_dss.recommender import Recommender


def test_weighted_rating_shrinks_small_samples():
    assert S.weighted_rating(5.0, 3, 3.6, 37) < S.weighted_rating(4.5, 3000, 3.6, 37)
    assert abs(S.weighted_rating(4.0, 1e9, 3.6, 37) - 4.0) < 1e-3


def test_shrunk_mean_bounds():
    v = S.shrunk_mean(5.0, 2, 3.6, 30)
    assert 3.6 < v < 5.0


def test_clean_drops_invalid_state_and_normalises_city(raw_business):
    c = clean_business(raw_business)
    assert "XMS" not in set(c.state) and set(c.city) == {"Philadelphia"}
    assert isinstance(c.categories_list.iloc[0], list)


def test_marts_gates(raw_business):
    c = clean_business(raw_business)
    marts, meta = build_all(c)
    assert not marts["state"].usable.any()      # only 55 businesses < 100 -> never "usable"
    assert marts["category"].n_businesses.max() <= len(c)
    assert {"category", "state", "city", "volume", "business"} <= set(marts)
    assert "spearman_all" in meta["volume"]


def test_trend_detects_planted_change(synthetic_reviews):
    t = R.trend_table(R.prepare(synthetic_reviews), min_reviews=20).set_index("business_id")
    assert t.loc["b1", "trend"] == "improving"
    assert t.loc["b2", "trend"] == "deteriorating"
    assert t.loc["b3", "trend"] == "stable"


def test_trend_insufficient_data():
    label, *_ = S.classify_trend(np.array([5.0]), np.array([1.0]), min_n=10)
    assert label == "insufficient data"


def test_recommender_similar_and_search(raw_business):
    c = clean_business(raw_business)
    marts, _ = build_all(c)
    rec = Recommender(marts["business"])
    res = rec.search(state="PA", category="Pizza", min_stars=0, min_reviews=0, top=5)
    assert len(res) > 0 and all("Pizza" in l for l in res.categories_list)
    sim = rec.similar(res.iloc[0].business_id, top=3, max_km=50)
    assert len(sim) == 3 and res.iloc[0].business_id not in set(sim.business_id)
    assert (sim.similarity >= 0).all()


def test_sentiment_explanation_is_exact():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    texts = ["great food lovely staff", "awful rude slow service", "okay meal average", "great lovely", "awful slow"] * 6
    y = ["positive", "negative", "neutral", "positive", "negative"] * 6
    v = TfidfVectorizer().fit(texts); m = LogisticRegression(max_iter=200).fit(v.transform(texts), y)
    from yelp_dss.sentiment import explain_linear
    e = explain_linear({"vectorizer": v, "model": m}, "great lovely food")
    x = v.transform(["great lovely food"]); k = list(m.classes_).index(e["pred"])
    total = sum(c for _, c in explain_linear({"vectorizer": v, "model": m}, "great lovely food", top=50)["terms"])
    assert abs(total + m.intercept_[k] - m.decision_function(x)[0][k]) < 1e-9
    assert e["pred"] == "positive"


def test_vader_labels():
    from yelp_dss.sentiment import vader_scores, vader_label
    assert vader_label(vader_scores("Absolutely wonderful, loved it!")["compound"]) == "positive"
    assert vader_label(vader_scores("Horrible, disgusting and rude.")["compound"]) == "negative"
