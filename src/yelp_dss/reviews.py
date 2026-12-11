"""Review-based marts (time series / trends). Works on the Parquet files produced by the notebook ETL."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import stats as S
from .config import MIN_REVIEWS_TREND, RECENT_MONTHS


def prepare(reviews: pd.DataFrame) -> pd.DataFrame:
    r = reviews[["business_id", "stars", "date"]].copy()
    r["date"] = pd.to_datetime(r["date"], errors="coerce")
    r = r.dropna(subset=["date", "stars"])
    r["year"] = r["date"].dt.year
    r["ym"] = r["date"].dt.to_period("M").dt.to_timestamp()
    return r


def yearly_series(r: pd.DataFrame, min_reviews: int = MIN_REVIEWS_TREND, top_n: int | None = 20000) -> pd.DataFrame:
    n = r.groupby("business_id").size()
    keep = n[n >= min_reviews].sort_values(ascending=False)
    if top_n:
        keep = keep.head(top_n)
    d = r[r.business_id.isin(keep.index)]
    return d.groupby(["business_id", "year"]).agg(n_reviews=("stars", "size"), mean_stars=("stars", "mean")).reset_index()


def trend_table(r: pd.DataFrame, months: int = RECENT_MONTHS, min_reviews: int = MIN_REVIEWS_TREND) -> pd.DataFrame:
    """Per business: mean stars in last `months` months (relative to dataset end) vs. before. Welch test."""
    end = r["date"].max()
    cut = end - pd.DateOffset(months=months)
    n = r.groupby("business_id").size()
    ids = n[n >= min_reviews].index
    d = r[r.business_id.isin(ids)]
    out = []
    for bid, g in d.groupby("business_id", sort=False):
        rec = g.loc[g.date > cut, "stars"].to_numpy()
        ear = g.loc[g.date <= cut, "stars"].to_numpy()
        label, delta, p = S.classify_trend(rec, ear, min_n=5)
        # slope over time (stars vs. fractional year)
        t = g["date"].map(pd.Timestamp.toordinal).to_numpy() / 365.25
        slope = float(np.polyfit(t, g["stars"].to_numpy(), 1)[0]) if len(g) > 2 and t.std() > 0 else float("nan")
        out.append((bid, len(g), len(rec), len(ear), ear.mean() if len(ear) else np.nan,
                    rec.mean() if len(rec) else np.nan, delta, p, slope, label))
    t = pd.DataFrame(out, columns=["business_id", "n_reviews", "n_recent", "n_earlier", "earlier_mean",
                                   "recent_mean", "delta", "p_value", "slope_per_year", "trend"])
    t.attrs["cutoff"] = str(cut.date()); t.attrs["end"] = str(end.date())
    return t


def category_year(r: pd.DataFrame, business: pd.DataFrame) -> pd.DataFrame:
    e = business[["business_id", "categories_list"]].explode("categories_list").rename(columns={"categories_list": "category"})
    m = r.merge(e, on="business_id").dropna(subset=["category"])
    return m.groupby(["category", "year"]).agg(n_reviews=("stars", "size"), mean_stars=("stars", "mean")).reset_index()
