import json, sys
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
MARTS = ROOT / "data" / "marts"
MODELS = ROOT / "models"
RED, GREY, BLUE, GREEN = "#d32323", "#8a8a85", "#2a6fdb", "#2e8b57"


def setup(title: str, icon: str = "⭐"):
    st.set_page_config(page_title=f"{title} · Yelp AI DSS", page_icon=icon, layout="wide")
    st.markdown("""<style>
    .block-container{padding-top:2rem;max-width:1250px}
    div[data-testid="stMetric"]{background:#f6f6f4;border-radius:10px;padding:10px 14px}
    .card{border:1px solid #e6e6e2;border-radius:12px;padding:14px 16px;margin-bottom:12px;background:#fff}
    .card h4{margin:0 0 4px 0;font-size:1.02rem}
    .pill{display:inline-block;background:#f1f1ee;border-radius:999px;padding:2px 10px;margin:2px 4px 0 0;font-size:.78rem}
    .badge{background:#d32323;color:#fff;border-radius:6px;padding:1px 8px;font-size:.78rem}
    .note{color:#6b6b66;font-size:.85rem}
    </style>""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def mart(name: str) -> pd.DataFrame | None:
    p = MARTS / f"{name}.parquet"
    return pd.read_parquet(p) if p.exists() else None


@st.cache_data(show_spinner=False)
def meta(name="meta") -> dict:
    p = MARTS / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else {}


@st.cache_resource(show_spinner="Loading recommender…")
def recommender():
    from yelp_dss.recommender import Recommender
    b = mart("business")
    st_ok = mart("state").query("usable").state
    return Recommender(b[b.state.isin(st_ok)])


@st.cache_resource(show_spinner=False)
def sentiment_model():
    import joblib
    p = MODELS / "sentiment_tfidf_logreg.joblib"
    return joblib.load(p) if p.exists() else None


def stars_html(x: float) -> str:
    full = int(round(x * 2)) / 2
    return "★" * int(full) + ("½" if full % 1 else "") + "☆" * (5 - int(full) - (1 if full % 1 else 0))


def need_reviews_notice():
    st.info("**Review-level marts not built yet.** This question needs the review time series "
            "(`review.json`, 6.99M rows – too large for Git). Run `scripts/build_review_marts.py` "
            "on your Parquet files (see the Colab runner in `notebooks/`) and commit the small output files in "
            "`data/marts/`. Nothing is simulated here.")
