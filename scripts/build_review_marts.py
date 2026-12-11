"""Step 2 – build review-based marts (question 4: trends) from the notebook's Parquet files.
Usage: python scripts/build_review_marts.py --reviews review_interactions.parquet [--sample review_sample.parquet]"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd
from yelp_dss import reviews as R
from yelp_dss.config import MARTS

ap = argparse.ArgumentParser()
ap.add_argument("--reviews", required=True, help="review_interactions.parquet (business_id, stars, date)")
ap.add_argument("--sample", default=None, help="review_sample.parquet with text -> adds VADER sentiment trend")
ap.add_argument("--out", default=str(MARTS))
a = ap.parse_args()
out = Path(a.out)
b = pd.read_parquet(out / "business.parquet")
r = R.prepare(pd.read_parquet(a.reviews, columns=["business_id", "stars", "date"]))
trend = R.trend_table(r)
cutoff = trend.attrs.get("cutoff")
trend = trend.merge(b[["business_id", "name", "city", "state"]], on="business_id", how="left")
trend.to_parquet(out / "trend_business.parquet", index=False, compression="zstd")
R.yearly_series(r).to_parquet(out / "trend_yearly.parquet", index=False, compression="zstd")
R.category_year(r, b).query("n_reviews >= 50").to_parquet(out / "trend_category_year.parquet", index=False)
meta = {"reviews": int(len(r)), "date_min": str(r.date.min().date()), "date_max": str(r.date.max().date()),
        "cutoff_recent": cutoff, "trend_counts": trend.trend.value_counts().to_dict()}
if a.sample:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    s = pd.read_parquet(a.sample, columns=["business_id", "stars", "date", "text"])
    sa = SentimentIntensityAnalyzer()
    s["compound"] = s["text"].map(lambda t: sa.polarity_scores(t)["compound"])
    s = R.prepare(s.assign(date=s["date"])).join(s["compound"])
    s.groupby("year").agg(n=("stars", "size"), mean_stars=("stars", "mean"), mean_compound=("compound", "mean")) \
        .reset_index().to_parquet(out / "sentiment_year.parquet", index=False)
    meta["sample_rows"] = int(len(s))
(out / "review_meta.json").write_text(json.dumps(meta, indent=2, default=str))
print(json.dumps(meta, indent=2, default=str))
