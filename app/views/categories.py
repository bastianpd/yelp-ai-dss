import streamlit as st, plotly.express as px
from utils import mart, meta, L, pretty, table, style, header, takeaway, how, RED, MUTED

header("Explore the market", "Which categories do customers love most?",
       "Average rating by type of business, ranked fairly so that small categories don't distort the picture.")
cat = mart("category"); C = meta()["global_mean_stars"]

c1, c2, c3 = st.columns([1.1, 1.4, 1])
min_n = c1.slider("Minimum number of businesses", 20, 500, 100, 10, help="Hides categories with too few businesses to be meaningful.")
OPTS = {"Fair rating score (recommended)": "shrunk_stars", "Average rating": "mean_stars",
        "Rating weighted by reviews": "review_weighted_stars", "Share rated 4★ or more": "pct_4plus"}
choice = c2.selectbox("Rank categories by", list(OPTS), help="‘Fair rating score’ gently adjusts small categories toward the overall average, so a handful of 5★ shops can’t take the top spot.")
top_n = c3.slider("How many to show", 5, 25, 12)
col = OPTS[choice]
d = cat[cat.n_businesses >= min_n].copy()
best, worst = d.sort_values(col, ascending=False).iloc[0], d.sort_values(col).iloc[0]
fmt = (lambda r: f"{r[col]*100:.0f}%") if col == "pct_4plus" else (lambda r: f"{r[col]:.2f}★")
takeaway(f"<b>{best.category}</b> comes first ({fmt(best)}, {int(best.n_businesses):,} businesses), while <b>{worst.category}</b> comes last ({fmt(worst)}). "
         f"The average across all businesses is {C:.2f}★.")
dp = pretty(d)
a, b = st.columns(2)
for container, asc, title, color in [(a, False, "Customers love these", RED), (b, True, "Customers are least happy with", MUTED)]:
    x = dp.sort_values(L[col], ascending=asc).head(top_n).iloc[::-1]
    f = px.bar(x, x=L[col], y=L["category"], orientation="h", title=title, color_discrete_sequence=[color],
               hover_data={L["n_businesses"]: True, L["total_reviews"]: True, L[col]: ":.2f"})
    f.update_traces(marker_cornerradius=6); f.update_yaxes(title=None)
    if col != "pct_4plus": f.update_xaxes(range=[max(1, x[L[col]].min() - .35), min(5, x[L[col]].max() + .1)])
    else: f.update_xaxes(ticksuffix="%")
    container.plotly_chart(style(f, 36 * top_n + 110), width="stretch")

st.subheader("Does the size of a category matter?")
f = px.scatter(dp, x=L["n_businesses"], y=L[col], size=L["total_reviews"], hover_name=L["category"], log_x=True,
               opacity=.55, color_discrete_sequence=[RED], size_max=38)
st.plotly_chart(style(f, 420), width="stretch")
st.caption("Each bubble is a category; bigger bubbles have more reviews. Large categories tend to sit near the overall average, small niche ones vary more.")
with st.expander("See all the numbers"):
    table(d.sort_values(col, ascending=False), ["category", "n_businesses", "total_reviews", "mean_stars", "shrunk_stars", "pct_4plus"])
how("""Each business has an average star rating. For every category we average the ratings of its businesses.
**Fair rating score** nudges categories with few businesses toward the overall average (the smaller the category, the stronger the nudge), which keeps tiny niches from topping the list by chance.
Ratings describe the reviewers' experience and are not a judgement on the whole industry: different categories set different expectations.""")
