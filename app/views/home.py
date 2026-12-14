import streamlit as st
from utils import mart, meta, tile, L

m = meta(); cat = mart("category"); state = mart("state"); vol = mart("volume")
n_rev = m.get("n_reviews_in_business_file", 0)
st.markdown(f"""
<div class="hero">
  <span class="eyebrow">Based on real Yelp reviews · 2005 – 2022</span>
  <h1>Discover what makes customers happy</h1>
  <p>Explore ratings from {m.get('n_businesses',0):,} businesses and millions of reviews. See which categories and cities
  customers love, which places are on the rise — and get recommendations that tell you <i>why</i>.</p>
  <div class="chips">
    <div class="chip"><b>{m.get('n_businesses',0):,}</b><span>businesses</span></div>
    <div class="chip"><b>{n_rev/1e6:.1f}M</b><span>reviews</span></div>
    <div class="chip"><b>{int(state['usable'].sum())}</b><span>states compared</span></div>
    <div class="chip"><b>{cat[cat.n_businesses>=30].shape[0]:,}</b><span>categories ranked</span></div>
  </div>
</div>""", unsafe_allow_html=True)

st.subheader("Four questions, answered")
items = [("workspace_premium", "Which categories do customers love?", "From wellness studios to telecom providers — see who wins on satisfaction.", "views/categories.py"),
         ("location_on", "Where are customers happiest?", "Compare states and cities on an interactive map.", "views/geography.py"),
         ("bar_chart", "Do popular places rate better?", "Find out how the number of reviews relates to the rating.", "views/volume.py"),
         ("query_stats", "Who is rising — or slipping?", "Spot businesses whose ratings changed over the last two years.", "views/trends.py")]
cols = st.columns(4)
for c, (ico, t, d, p) in zip(cols, items):
    with c:
        tile(ico, t, d); st.page_link(p, label="Explore →")

st.write("")
top = cat[cat.n_businesses >= 100].iloc[0]; low = cat[cat.n_businesses >= 100].iloc[-1]
ts = state[state.usable].sort_values("mean_stars", ascending=False)
big = vol.iloc[-1]
st.subheader("A few things we found")
f = st.columns(3)
f[0].markdown(f'<div class="fact"><b>{top.mean_stars:.1f}★ · {top.category}</b><span>is the best-loved category (among those with 100+ businesses). Last place: {low.category} at {low.mean_stars:.1f}★.</span></div>', unsafe_allow_html=True)
f[1].markdown(f'<div class="fact"><b>{ts.iloc[0].state} vs {ts.iloc[-1].state}</b><span>{ts.iloc[0].state} has the highest average rating ({ts.iloc[0].mean_stars:.2f}★); {ts.iloc[-1].state} the lowest ({ts.iloc[-1].mean_stars:.2f}★).</span></div>', unsafe_allow_html=True)
f[2].markdown(f'<div class="fact"><b>{big.mean_stars:.2f}★ at {big.bin} reviews</b><span>Businesses with the most reviews are rated higher on average — only {big.pct_1_2*100:.0f}% score 2★ or less.</span></div>', unsafe_allow_html=True)

st.write("")
st.subheader("Smart tools")
c1, c2 = st.columns(2)
with c1:
    tile("storefront", "Find a place", "Browse like an online store: filter by city, category, price and rating — then ask for “places like this one”, with the reasons.")
    st.page_link("views/recommender.py", label="Start browsing →")
with c2:
    tile("rate_review", "Read a review", "Paste any review and see whether it sounds positive or negative — and exactly which words made the difference.")
    st.page_link("views/sentiment.py", label="Try it →")
st.write("")
st.caption("Data: Yelp Open Dataset, used for academic and personal purposes. This site is an independent project and is not affiliated with Yelp.")
