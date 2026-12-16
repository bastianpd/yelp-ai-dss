"""Shared look & feel, friendly labels and small UI helpers for the whole app."""
import json, sys
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st
from icons import icon

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
MARTS, MODELS = ROOT / "data" / "marts", ROOT / "models"

# ---- palette -------------------------------------------------------------------------------
BLUE, CORAL, INK, MUTED, TEAL, SAND = "#072A66", "#FF7A59", "#1F2430", "#7A7F8C", "#1B998B", "#FFF4EE"

pio.templates["yelp"] = go.layout.Template(layout=dict(
    font=dict(family="Plus Jakarta Sans, Inter, sans-serif", color=INK, size=13),
    colorway=[BLUE, CORAL, TEAL, "#072A66", "#5B6C8F", "#9AA0AD"],
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    xaxis=dict(gridcolor="#EFE7E2", zeroline=False, linecolor="#E5DAD3", title_font=dict(size=12, color=MUTED)),
    yaxis=dict(gridcolor="#EFE7E2", zeroline=False, linecolor="#E5DAD3", title_font=dict(size=12, color=MUTED)),
    hoverlabel=dict(bgcolor="white", font_size=13, bordercolor="#E5DAD3"),
    legend=dict(orientation="h", y=1.12, x=0, title=None),
    title=dict(font=dict(size=16), x=0, xanchor="left"),
    margin=dict(l=10, r=10, t=50, b=10)))
pio.templates.default = "yelp"

# ---- friendly names for every data column (nothing technical reaches the screen) ------------
L = {
    "category": "Category", "state": "State", "city": "City", "name": "Business", "label": "Place",
    "n_businesses": "Businesses", "total_reviews": "Total reviews", "n_reviews": "Reviews",
    "mean_stars": "Average rating (★)", "median_stars": "Typical rating (★)", "std_stars": "Disagreement between reviewers",
    "shrunk_stars": "Fair rating score (★)", "review_weighted_stars": "Rating weighted by reviews (★)",
    "pct_4plus": "Businesses rated 4★ or more (%)", "pct_1_2": "Businesses rated 2★ or less (%)",
    "bin": "Number of reviews", "review_count": "Number of reviews", "stars": "Rating (★)",
    "earlier_mean": "Earlier rating (★)", "recent_mean": "Recent rating (★)", "delta": "Change (★)",
    "n_recent": "Recent reviews", "n_earlier": "Earlier reviews", "year": "Year", "mean_compound": "Tone of reviews",
    "n": "Businesses", "spearman": "Link between reviews and rating", "weighted_rating": "Fair rating score (★)",
    "distance_km": "Distance (km)", "similarity": "Match",
}
PCT = {"pct_4plus", "pct_1_2"}
STARS = {"mean_stars", "median_stars", "shrunk_stars", "review_weighted_stars", "earlier_mean", "recent_mean",
         "stars", "weighted_rating"}


def pretty(df: pd.DataFrame) -> pd.DataFrame:
    """Rename columns to human labels and turn shares (0-1) into percentages."""
    d = df.copy()
    for c in PCT & set(d.columns):
        d[c] = (d[c] * 100).round(1)
    return d.rename(columns=L)


def table(df: pd.DataFrame, cols: list[str], height=None):
    d = pretty(df[cols])
    cfg = {}
    for c in cols:
        if c in PCT: cfg[L[c]] = st.column_config.NumberColumn(format="%.1f%%")
        elif c in STARS: cfg[L[c]] = st.column_config.NumberColumn(format="%.2f")
        elif c == "delta": cfg[L[c]] = st.column_config.NumberColumn(format="%+.2f")
    kw = {"height": height} if height else {}
    st.dataframe(d, column_config=cfg, hide_index=True, width="stretch", **kw)


def style(fig, height=None, pct_axis=None):
    if height: fig.update_layout(height=height)
    if pct_axis: getattr(fig, f"update_{pct_axis}axes")(ticksuffix="%")
    return fig


# ---- page chrome -----------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
.stApp, h1, h2, h3, h4, p, label, li, button, input, textarea {font-family:'Plus Jakarta Sans',sans-serif;}
.stApp {background: linear-gradient(180deg,#FFFDFB 0%,#FFF8F4 100%);}
.block-container {padding-top:3.4rem; max-width:1240px;}
#MainMenu, footer {visibility:hidden;}
h1 {font-weight:800; letter-spacing:-.02em;}
h2, h3 {font-weight:700; letter-spacing:-.01em;}
section[data-testid="stSidebar"] {background:#fff; border-right:1px solid #F0E6E0;}

.hero {background: radial-gradient(1200px 400px at 90% -20%, #FF9A7B55, transparent),
        linear-gradient(120deg,#B81414 0%,#D32323 45%,#FF6B4A 100%);
       border-radius:24px; padding:44px 46px; color:#fff; margin-bottom:26px;
       box-shadow:0 18px 40px -18px rgba(211,35,35,.55);}
.hero .eyebrow {display:inline-block; background:rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.35);
       padding:4px 14px; border-radius:999px; font-size:.8rem; font-weight:600; letter-spacing:.02em;}
.hero h1 {color:#fff; font-size:2.7rem; line-height:1.1; margin:16px 0 10px 0; max-width:760px;}
.hero p {font-size:1.12rem; opacity:.95; max-width:700px; margin:0;}
.chips {display:flex; flex-wrap:wrap; gap:12px; margin-top:26px;}
.chip {background:rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.3); border-radius:14px; padding:10px 18px;
       backdrop-filter: blur(4px);}
.chip b {display:block; font-size:1.45rem; font-weight:800;} .chip span {font-size:.78rem; opacity:.9;}

.pagehead {margin:2px 0 18px 0;}
.pagehead .kicker {color:#D32323; font-weight:700; font-size:.8rem; letter-spacing:.08em; text-transform:uppercase;}
.pagehead h1 {font-size:2.05rem; margin:.15rem 0 .25rem 0;}
.pagehead p {color:#6b707c; font-size:1.05rem; margin:0;}

.tile {background:#fff; border:1px solid #F0E6E0; border-radius:18px; padding:20px 20px 14px 20px;
       box-shadow:0 8px 24px -16px rgba(31,36,48,.25); transition:transform .15s, box-shadow .15s; height:100%;}
.tile:hover {transform:translateY(-3px); box-shadow:0 16px 30px -16px rgba(211,35,35,.35);}
.tile .ico {width:48px;height:48px;border-radius:14px;display:flex;align-items:center;justify-content:center;
       background:#FFF0EA; margin-bottom:12px;}
.verdict {display:flex;align-items:center;gap:12px;background:#fff;border:1px solid #F0E6E0;border-radius:16px;padding:12px 16px;margin-bottom:8px;}
.verdict b {font-size:1.25rem;font-weight:800;display:block;line-height:1.2;} .verdict span {color:#7A7F8C;font-size:.85rem;}
.tile h4 {margin:0 0 4px 0; font-size:1.08rem; font-weight:700;}
.tile p {margin:0 0 6px 0; color:#6b707c; font-size:.93rem;}

.takeaway {background:#FFF4EE; border-left:5px solid #D32323; border-radius:12px; padding:14px 18px; margin:6px 0 18px 0;
       font-size:1.02rem;}
.takeaway small {display:block; color:#D32323; font-weight:700; letter-spacing:.06em; text-transform:uppercase; margin-bottom:2px;}
.fact {background:#fff;border:1px solid #F0E6E0;border-radius:16px;padding:16px 18px;}
.fact b {font-size:1.5rem; color:#D32323; display:block; font-weight:800;}
.fact span {color:#6b707c; font-size:.92rem;}

.shop {min-height:158px; background:#fff; border:1px solid #F0E6E0; border-radius:18px; padding:16px 18px 12px 18px; margin-bottom:6px;
       box-shadow:0 8px 24px -18px rgba(31,36,48,.3); position:relative;}
.shop h4 {margin:0 0 2px 0; font-size:1.05rem; font-weight:700; padding-right:70px;}
.shop .meta {color:#6b707c; font-size:.88rem;}
.shop .stars {color:#F4A100; letter-spacing:1px; font-size:1.02rem;}
.shop .score {position:absolute; top:14px; right:14px; background:#D32323; color:#fff; border-radius:10px;
       padding:3px 9px; font-weight:800; font-size:.95rem;}
.pill {display:inline-block; background:#F6EFEA; color:#5a4d46; border-radius:999px; padding:2px 11px; margin:6px 5px 0 0; font-size:.78rem; font-weight:500;}
.pill.match {background:#E3F6F3; color:#0f6b61;}
.badge {display:inline-block; background:#E3F6F3; color:#0f6b61; border-radius:6px; padding:1px 8px; font-size:.74rem; font-weight:700; margin-left:6px;}
.note {color:#7A7F8C; font-size:.86rem;}
div[data-testid="stMetric"] {background:#fff; border:1px solid #F0E6E0; border-radius:16px; padding:12px 16px;}
div[data-testid="stMetricValue"] {font-weight:800;}
.stButton>button, .stLinkButton>a {border-radius:12px; font-weight:600;}
details {border-radius:14px !important; background:#fff;}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def header(kicker: str, title: str, sub: str):
    st.markdown(f'<div class="pagehead"><div class="kicker">{kicker}</div><h1>{title}</h1><p>{sub}</p></div>', unsafe_allow_html=True)


def takeaway(text: str):
    st.markdown(f'<div class="takeaway"><small>What the data says</small>{text}</div>', unsafe_allow_html=True)


def tile(icon_name: str, title: str, text: str):
    st.markdown(f'<div class="tile"><div class="ico">{icon(icon_name, 26, "#D32323")}</div><h4>{title}</h4><p>{text}</p></div>', unsafe_allow_html=True)


def how(text: str):
    with st.expander("How we calculated this"):
        st.markdown(text)


def stars_html(x: float) -> str:
    full = int(x); half = (x - full) >= 0.5
    return "★" * full + ("½" if half else "") + "☆" * (5 - full - (1 if half else 0))


# ---- data access ----------------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def mart(name: str):
    p = MARTS / f"{name}.parquet"
    return pd.read_parquet(p) if p.exists() else None


@st.cache_data(show_spinner=False)
def meta(name="meta") -> dict:
    p = MARTS / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else {}


@st.cache_resource(show_spinner="Getting things ready…")
def recommender():
    from yelp_dss.recommender import Recommender
    b = mart("business")
    return Recommender(b[b.state.isin(mart("state").query("usable").state)])


@st.cache_resource(show_spinner=False)
def sentiment_model():
    import joblib
    p = MODELS / "sentiment_tfidf_logreg.joblib"
    return joblib.load(p) if p.exists() else None


def coming_soon():
    st.info("This view is being prepared and will appear here shortly.")


def verdict(label: str, detail: str):
    """Sentiment verdict with a Google icon: label in {positive, neutral, negative}."""
    ico = {"positive": ("sentiment_satisfied", TEAL), "neutral": ("sentiment_neutral", "#F4B942"),
           "negative": ("sentiment_dissatisfied", RED)}[label]
    st.markdown(f'<div class="verdict">{icon(ico[0], 38, ico[1])}<div><b>{label.title()}</b><span>{detail}</span></div></div>', unsafe_allow_html=True)
