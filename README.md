# Yelp Insights: What Makes Customers Happy? Analysis, Sentiment and Explainable Recommendations
**An explainable analytics platform for customer-experience intelligence and personalised business recommendations.**


An end-to-end project on the Yelp Open Dataset: 150,209 businesses (after cleaning) and 6.99M reviews (2005–2022). It covers (1) data quality fixes (mislabelled state, duplicates, city normalisation), (2) category/state/city satisfaction with fair rankings for small samples, (3) the relationship between review volume and rating, (4) rising vs slipping businesses (last 24 months vs earlier, Welch t-test, minimum change 0.25★), (5) sentiment analysis (VADER baseline and TF-IDF + logistic regression: 82.6% accuracy, macro-F1 0.73, grouped split by business to avoid leakage) and (6) a content-based recommender evaluated offline against a popularity baseline (Recall@10 7.7% vs 9.8%, so popularity won). Neutral reviews are the hardest class. Ratings are business-level averages from a curated sample, so patterns are descriptive, not causal. Live app: https://yelp-ai-dss-p2s.streamlit.app/ · Code: https://github.com/bastianpd/yelp-ai-dss

> Dataset: [Yelp Open Dataset](https://www.yelp.com/dataset) (150,346 businesses; 6.99M reviews, 2005-2022). The raw files are **never committed**; only small, reproducible marts are.

## The 4 business questions → where to answer them
| Question | App page | Method |
|---|---|---|
| Which categories show the highest satisfaction? | Top categories | per-category mean stars with Bayesian shrinkage + n≥30 gate |
| How does satisfaction vary across cities/states? | Cities & states | state (n≥100) and city (n≥50) aggregates, map, `XMS` label error removed |
| Is review volume related to rating? | Popularity vs rating | Spearman ρ + volume buckets + dispersion |
| Who is improving / deteriorating? | Rising & falling | recent 24 months vs earlier, Welch t-test (p<.05) and Δ≥0.25★ — needs review marts |

Plus **Find a place** (e-commerce-style catalogue with explainable "more like this"), **Read a review** (sentiment with word-level explanations) and **Data & methods** (quality, model performance, limits).

## Findings computed from the data (business file, 150,209 businesses after cleaning)
- **Volume vs rating:** overall Spearman ρ ≈ −0.002 (p=0.55) – but the relation is non-monotonic: among businesses with ≥50 reviews ρ = +0.116, mean stars rise from 3.64 (50-99 reviews) to 4.08 (1000+) and the share ≤2★ falls from 6.6% to 0%.
- **Geography (n≥100 businesses):** CA 4.00★ is highest, DE 3.36★ and IL 3.37★ lowest among the 14 usable states.
- **Categories (n≥100):** Reiki (4.68★), Event Photography, Barre Classes, Pilates lead; Television/Internet Service Providers, Property Management and Apartments are lowest (2.05–2.58★).
- Review-based results (trends, sentiment metrics, recommender metrics) are produced by the Colab runner and appear in the app only after you run it – **nothing is simulated.**

## Architecture
```
Yelp zips (local/Drive, NOT in Git)
   └─ notebooks/01_analysis_and_modeling.ipynb  (ZIP→Parquet ETL, EDA, VADER, ABSA, topics, CF, XAI)
        └─ scripts/build_marts.py          business.json  → data/marts/*.parquet   (≈9 MB)
        └─ scripts/build_review_marts.py   review parquet → trend_*.parquet, sentiment_year.parquet
        └─ scripts/train_sentiment.py      review_sample  → models/*.joblib + model card (grouped split)
        └─ scripts/evaluate_recommender.py review parquet → Recall/NDCG@K (popularity vs content)
src/yelp_dss/   clean · stats · marts · reviews · sentiment (exact linear XAI) · recommender
app/            Streamlit app: Home.py (navigation) + views/ (one file per page) + utils.py (theme, friendly labels)
tests/          pytest (synthetic fixtures, test-only) + page smoke test · CI in .github/workflows
```
## Run locally
```bash
pip install -r requirements-dev.txt
python scripts/build_marts.py --business /path/to/yelp_academic_dataset_business.json.zip   # once
pytest -q && streamlit run app/Home.py
```
Docker: `docker build -t yelp-dss . && docker run -p 8501:8501 yelp-dss`. Deployment: see [DEPLOY.md](DEPLOY.md).

## Design decisions & limitations
- Ratings are business-level averages; Yelp open data is a sample, not a census. Differences across states/categories are descriptive, not causal.
- Bayesian weighted rating / shrinkage prevents tiny samples from topping rankings.
- Sentiment labels come from stars (weak supervision); the neutral class is weakest (notebook: recall ≈ 0.28).
- The recommender blend weight (content vs quality) is a transparent, adjustable choice, not a tuned optimum; offline metrics come from `evaluate_recommender.py`.
- Reference paper (Alam et al., *Yelp Dataset Analysis using Scalable Big Data*) used only as a methodological baseline.
