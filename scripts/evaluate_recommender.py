"""Step 4 – offline ranking evaluation (leave-last-out, temporal) of recommenders.
Compares: popularity-in-city (weighted rating) vs. content profile (TF-IDF of items the user liked).
Usage: python scripts/evaluate_recommender.py --reviews review_interactions.parquet --users 3000 --k 10"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np, pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from yelp_dss.recommender import Recommender
from yelp_dss.config import MARTS

ap = argparse.ArgumentParser()
ap.add_argument("--reviews", required=True); ap.add_argument("--users", type=int, default=3000)
ap.add_argument("--k", type=int, default=10); ap.add_argument("--min-hist", type=int, default=5)
a = ap.parse_args()
b = pd.read_parquet(MARTS / "business.parquet"); b = b[b.is_open == 1]
rec = Recommender(b)
r = pd.read_parquet(a.reviews, columns=["user_id", "business_id", "stars", "date"])
r = r[r.business_id.isin(rec.idx) & (r.stars >= 4)].sort_values("date")
cnt = r.groupby("user_id").size(); r = r[r.user_id.isin(cnt[cnt >= a.min_hist].index)]
users = pd.Series(r.user_id.unique()).sample(min(a.users, r.user_id.nunique()), random_state=42)
bs = rec.b; wr = bs.weighted_rating.to_numpy(); city_of = bs.city + "|" + bs.state
hits = {"popularity": [], "content": []}; ndcg = {"popularity": [], "content": []}
for u in users:
    h = r[r.user_id == u]; test = h.iloc[-1].business_id; hist = h.iloc[:-1].business_id.tolist()
    ti = rec.idx[test]; seen = {rec.idx[x] for x in hist}
    cand = np.where(city_of.to_numpy() == city_of.iloc[ti])[0]; cand = np.array([c for c in cand if c not in seen])
    if len(cand) < a.k + 1: continue
    pop = cand[np.argsort(-wr[cand])][:a.k]
    prof = np.asarray(rec.X[[rec.idx[x] for x in hist]].mean(axis=0))
    sc = cosine_similarity(prof, rec.X[cand]).ravel(); con = cand[np.argsort(-sc)][:a.k]
    for name, lst in [("popularity", pop), ("content", con)]:
        pos = np.where(lst == ti)[0]
        hits[name].append(1.0 if len(pos) else 0.0); ndcg[name].append(1 / np.log2(pos[0] + 2) if len(pos) else 0.0)
res = {n: {f"recall@{a.k}": float(np.mean(hits[n])), f"ndcg@{a.k}": float(np.mean(ndcg[n])), "n_users": len(hits[n])} for n in hits}
(MARTS / "recommender_eval.json").write_text(json.dumps(res, indent=2)); print(json.dumps(res, indent=2))
