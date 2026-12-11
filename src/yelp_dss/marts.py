"""Build the small analytical marts (committed to Git) from the cleaned business table."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import stats as S
from .config import (MIN_BUSINESSES_STATE, MIN_BUSINESSES_CITY, MIN_BUSINESSES_CATEGORY)


def add_weighted_rating(b: pd.DataFrame):
    C = float(b["stars"].mean())
    m = float(b["review_count"].quantile(0.75))
    b = b.copy()
    b["weighted_rating"] = S.weighted_rating(b["stars"], b["review_count"], C, m)
    return b, C, m


def category_mart(b: pd.DataFrame, C: float) -> pd.DataFrame:
    e = b[["business_id", "stars", "review_count", "state", "categories_list"]].explode("categories_list")
    e = e.rename(columns={"categories_list": "category"}).dropna(subset=["category"])
    e["w"] = e["stars"] * e["review_count"]
    g = e.groupby("category").agg(n_businesses=("business_id", "nunique"), total_reviews=("review_count", "sum"),
                                  mean_stars=("stars", "mean"), sum_w=("w", "sum"),
                                  pct_4plus=("stars", lambda s: float((s >= 4).mean()))).reset_index()
    g["review_weighted_stars"] = g["sum_w"] / g["total_reviews"].replace(0, np.nan)
    g["shrunk_stars"] = S.shrunk_mean(g["mean_stars"], g["n_businesses"], C, k=30)
    g = g.drop(columns="sum_w")
    g["usable"] = g["n_businesses"] >= MIN_BUSINESSES_CATEGORY
    return g.sort_values("shrunk_stars", ascending=False).reset_index(drop=True)


def geo_mart(b: pd.DataFrame, level: str, C: float) -> pd.DataFrame:
    keys = ["state"] if level == "state" else ["state", "city"]
    thr = MIN_BUSINESSES_STATE if level == "state" else MIN_BUSINESSES_CITY
    b = b.assign(w=b["stars"] * b["review_count"])
    g = b.groupby(keys).agg(n_businesses=("business_id", "count"), total_reviews=("review_count", "sum"),
                            mean_stars=("stars", "mean"), sum_w=("w", "sum"),
                            pct_4plus=("stars", lambda s: float((s >= 4).mean())),
                            pct_1_2=("stars", lambda s: float((s <= 2).mean())),
                            lat=("latitude", "mean"), lon=("longitude", "mean")).reset_index()
    g["review_weighted_stars"] = g["sum_w"] / g["total_reviews"]
    g["shrunk_stars"] = S.shrunk_mean(g["mean_stars"], g["n_businesses"], C, k=20)
    g = g.drop(columns="sum_w")
    g["usable"] = g["n_businesses"] >= thr
    return g.sort_values("shrunk_stars", ascending=False).reset_index(drop=True)


def volume_mart(b: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    edges = [0, 5, 10, 20, 50, 100, 250, 500, 1000, 1e9]
    labels = ["<5", "5-9", "10-19", "20-49", "50-99", "100-249", "250-499", "500-999", "1000+"]
    b = b.assign(bin=pd.cut(b["review_count"], edges, labels=labels, right=False))
    g = b.groupby("bin", observed=True).agg(n_businesses=("business_id", "count"), mean_stars=("stars", "mean"),
                                            median_stars=("stars", "median"), std_stars=("stars", "std"),
                                            pct_4plus=("stars", lambda s: float((s >= 4).mean())),
                                            pct_1_2=("stars", lambda s: float((s <= 2).mean()))).reset_index()
    g["bin"] = g["bin"].astype(str)
    r_all, p_all = S.spearman(b["review_count"], b["stars"])
    r5, p5 = S.spearman(b.loc[b.review_count >= 50, "review_count"], b.loc[b.review_count >= 50, "stars"])
    # within-state correlations
    rows = []
    for st, d in b.groupby("state"):
        if len(d) >= MIN_BUSINESSES_STATE:
            r, p = S.spearman(d["review_count"], d["stars"])
            rows.append({"state": st, "n": len(d), "spearman": r, "p": p})
    summ = {"spearman_all": r_all, "p_all": p_all, "spearman_ge50": r5, "p_ge50": p5, "n": int(len(b)),
            "by_state": rows}
    return g, summ


def build_all(b: pd.DataFrame):
    b, C, m = add_weighted_rating(b)
    cat = category_mart(b, C)
    state = geo_mart(b, "state", C)
    city = geo_mart(b, "city", C)
    vol, vsumm = volume_mart(b)
    meta = {"global_mean_stars": C, "wr_m": m, "n_businesses": int(len(b)),
            "n_reviews_in_business_file": int(b["review_count"].sum()),
            "volume": vsumm}
    return {"business": b, "category": cat, "state": state, "city": city, "volume": vol}, meta
