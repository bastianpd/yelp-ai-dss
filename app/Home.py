import streamlit as st
from utils import setup, mart, meta, MARTS
import plotly.express as px

setup("Home", "🍽️")
m = meta(); b = mart("business")
st.title("Yelp AI Decision Support System")
st.caption("Explainable analytics for customer-experience intelligence · Data Analysis → Data Engineering → ML/NLP → XAI")

c = st.columns(4)
c[0].metric("Businesses analysed", f"{m.get('n_businesses', 0):,}")
c[1].metric("Reviews counted (business file)", f"{m.get('n_reviews_in_business_file', 0):,}")
c[2].metric("Mean rating (global)", f"{m.get('global_mean_stars', 0):.2f} ★")
c[3].metric("States usable (n≥100)", int(mart("state")["usable"].sum()))

st.subheader("Ask the data")
cols = st.columns(4)
items = [("1 · Categories", "Which categories show the highest satisfaction?", "pages/1_Categories.py"),
         ("2 · Geography", "How does satisfaction vary across cities and states?", "pages/2_Geography.py"),
         ("3 · Volume vs rating", "Is review volume related to rating?", "pages/3_Volume_vs_Rating.py"),
         ("4 · Trends", "Who is improving or deteriorating over time?", "pages/4_Trends.py")]
for col, (t, q, p) in zip(cols, items):
    with col:
        st.markdown(f'<div class="card"><h4>{t}</h4><span class="note">{q}</span></div>', unsafe_allow_html=True)
        st.page_link(p, label="Open →")

st.subheader("Use the models")
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown('<div class="card"><h4>🛍️ Explainable recommender</h4><span class="note">Browse like an e-commerce catalogue: filter, sort, and get “similar places” with the reason why.</span></div>', unsafe_allow_html=True)
    st.page_link("pages/5_Recommender.py", label="Open →")
with c2:
    st.markdown('<div class="card"><h4>💬 Sentiment + XAI</h4><span class="note">Paste a review; see the prediction and which words drove it.</span></div>', unsafe_allow_html=True)
    st.page_link("pages/6_Sentiment_XAI.py", label="Open →")
with c3:
    st.markdown('<div class="card"><h4>🧪 Data quality & model cards</h4><span class="note">Limitations, sampling, validation – what you can and cannot conclude.</span></div>', unsafe_allow_html=True)
    st.page_link("pages/7_Quality_and_Models.py", label="Open →")

st.subheader("How the system is built")
st.markdown("""
```
Yelp zips (not in Git) ──ETL──▶ Parquet (Drive/Colab) ──scripts/──▶ small marts (data/marts, in Git)
                                                          │                      │
                                  train_sentiment.py ─────┘             Streamlit app (this site)
                                  (TF-IDF+LogReg, grouped split)         DuckDB/Pandas · Plotly · XAI
```
**Principle:** the raw dataset never goes to GitHub. Only aggregated, reproducible marts and small model artifacts are versioned, so the app deploys anywhere in seconds.
""")
st.caption("Dataset: Yelp Open Dataset (academic/personal use). Not affiliated with Yelp. Figures on every page are computed from the data – none are simulated.")
