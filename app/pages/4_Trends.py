import streamlit as st, plotly.express as px
from utils import setup, mart, meta, need_reviews_notice, RED, GREEN
setup("Trends", "📉")
st.title("4 · Which businesses are improving vs. deteriorating over time?")
t = mart("trend_business")
if t is None:
    need_reviews_notice(); st.stop()
rm = meta("review_meta")
st.caption(f"Reviews {rm.get('date_min')} → {rm.get('date_max')}. 'Recent' = last 24 months (after {rm.get('cutoff_recent')}); compared with all earlier reviews using Welch's t-test (p<0.05) and a minimum change of 0.25★.")
c = st.columns(4)
vc = t.trend.value_counts()
for col, k in zip(c, ["improving", "deteriorating", "stable", "insufficient data"]):
    col.metric(k.title(), f"{int(vc.get(k, 0)):,}")
f1, f2, f3 = st.columns(3)
states = sorted(t.state.dropna().unique())
sel = f1.multiselect("State", states)
kind = f2.selectbox("Trend", ["improving", "deteriorating"])
minr = f3.slider("Min. reviews", 20, 500, 50)
d = t[(t.trend == kind) & (t.n_reviews >= minr)]
if sel: d = d[d.state.isin(sel)]
d = d.sort_values("delta", ascending=(kind == "deteriorating")).head(50)
st.dataframe(d[["name", "city", "state", "n_reviews", "earlier_mean", "recent_mean", "delta", "p_value"]], hide_index=True, width="stretch")
y = mart("trend_yearly")
if y is not None and len(d):
    st.subheader("Inspect a business")
    names = (d.name + " — " + d.city + " (" + d.business_id.str[:6] + ")").tolist()
    pick = st.selectbox("Business", names)
    bid = d.iloc[names.index(pick)].business_id
    z = y[y.business_id == bid]
    if len(z):
        fig = px.line(z, x="year", y="mean_stars", markers=True, color_discrete_sequence=[RED if kind == "deteriorating" else GREEN])
        fig.update_yaxes(range=[1, 5]); st.plotly_chart(fig, width="stretch")
sy = mart("sentiment_year")
if sy is not None:
    st.subheader("Text sentiment over time (5% sample, VADER)")
    st.plotly_chart(px.line(sy, x="year", y=["mean_stars", "mean_compound"], markers=True), width="stretch")
