"""Explainable content + quality recommender over the business table (no raw reviews needed)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def haversine_km(lat1, lon1, lat2, lon2):
    p = np.pi / 180
    a = (np.sin((lat2 - lat1) * p / 2) ** 2 + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2)
    return 12742 * np.arcsin(np.sqrt(a))


class Recommender:
    def __init__(self, business: pd.DataFrame):
        b = business.reset_index(drop=True).copy()
        b["doc"] = b["categories_list"].map(lambda l: " ".join(c.replace(" ", "_").replace("&", "and") for c in l)) + " " + b["tags"].fillna("")
        self.b = b
        self.vec = TfidfVectorizer(token_pattern=r"[A-Za-z0-9_]+", min_df=2, sublinear_tf=True)
        self.X = self.vec.fit_transform(b["doc"])
        self.names = np.array(self.vec.get_feature_names_out())
        self.idx = {bid: i for i, bid in enumerate(b["business_id"])}

    def search(self, state=None, city=None, category=None, min_stars=0.0, min_reviews=0, price=None,
               only_open=True, sort="best", top=24):
        d = self.b
        m = np.ones(len(d), bool)
        if state: m &= d.state.eq(state).to_numpy()
        if city: m &= d.city.eq(city).to_numpy()
        if category: m &= d.categories_list.map(lambda l: category in l).to_numpy()
        if only_open: m &= d.is_open.eq(1).to_numpy()
        m &= (d.stars >= min_stars).to_numpy() & (d.review_count >= min_reviews).to_numpy()
        if price: m &= d.price_range.isin(price).to_numpy()
        r = d[m]
        key = {"best": "weighted_rating", "reviews": "review_count", "stars": "stars"}[sort]
        return r.sort_values(key, ascending=False).head(top)

    def similar(self, business_id, top=10, max_km=25.0, alpha=0.7):
        """score = alpha * cosine(content) + (1-alpha) * normalised weighted rating; filtered to nearby places."""
        i = self.idx[business_id]
        q = self.b.iloc[i]
        sim = cosine_similarity(self.X[i], self.X).ravel()
        dist = haversine_km(q.latitude, q.longitude, self.b.latitude.to_numpy(), self.b.longitude.to_numpy())
        ok = (dist <= max_km) & (np.arange(len(self.b)) != i) & self.b.is_open.eq(1).to_numpy()
        wr = self.b.weighted_rating.to_numpy()
        wrn = (wr - wr.min()) / (wr.max() - wr.min())
        score = np.where(ok, alpha * sim + (1 - alpha) * wrn, -1)
        order = np.argsort(-score)[:top]
        out = self.b.iloc[order].copy()
        out["similarity"] = sim[order]; out["score"] = score[order]; out["distance_km"] = dist[order]
        out["why"] = [self.explain(i, j) for j in order]
        return out

    def explain(self, i, j, k=4):
        """Top shared content terms (generic attribute tags such as "none" are skipped)."""
        common = self.X[i].multiply(self.X[j]).tocoo()
        if common.nnz == 0:
            return []
        o = np.argsort(-common.data)
        terms = [self.names[common.col[t]].replace("_", " ") for t in o]
        terms = [t for t in terms if not t.endswith("none") and t != "hastv"]
        return terms[:k]
