import streamlit as st
from utils import setup, mart, recommender, stars_html
setup("Recommender", "🛍️")
st.title("Explainable recommender")
st.caption("Browse like a catalogue. Ranking uses a Bayesian weighted rating, so a 5★ place with 3 reviews does not beat a 4.5★ place with 3,000.")
rec = recommender(); b = rec.b
with st.sidebar:
    st.header("Filters")
    state = st.selectbox("State", sorted(b.state.unique()), index=sorted(b.state.unique()).index("PA"))
    cities = b[b.state == state].city.value_counts()
    city = st.selectbox("City", list(cities.index[:200]))
    cats = b[(b.state == state) & (b.city == city)].categories_list.explode().value_counts()
    cat = st.selectbox("Category", ["(any)"] + list(cats.index[:80]), index=1 if len(cats) else 0)
    min_stars = st.slider("Min. stars", 1.0, 5.0, 3.5, 0.5)
    min_rev = st.slider("Min. reviews", 0, 500, 20, 10)
    price = st.multiselect("Price range", [1, 2, 3, 4], format_func=lambda x: "$" * x)
    sort = st.radio("Sort by", ["best", "reviews", "stars"], format_func={"best": "Best (weighted)", "reviews": "Most reviewed", "stars": "Highest stars"}.get)
res = rec.search(state, city, None if cat == "(any)" else cat, min_stars, min_rev, price or None, True, sort, 24)
st.write(f"**{len(res)}** results in {city}, {state}")
if "sel" not in st.session_state: st.session_state.sel = None
cols = st.columns(3)
for i, (_, r) in enumerate(res.iterrows()):
    with cols[i % 3]:
        pills = "".join(f'<span class="pill">{c}</span>' for c in r.categories_list[:4])
        pr = "$" * int(r.price_range) if r.price_range == r.price_range else ""
        st.markdown(f'<div class="card"><h4>{r["name"]}</h4><span style="color:#d32323">{stars_html(r.stars)}</span> {r.stars:.1f} · {r.review_count:,} reviews {pr}<br>{pills}<br><span class="note">weighted score {r.weighted_rating:.2f}</span></div>', unsafe_allow_html=True)
        if st.button("Find similar", key=r.business_id):
            st.session_state.sel = r.business_id
if st.session_state.sel and st.session_state.sel in rec.idx:
    q = b.iloc[rec.idx[st.session_state.sel]]
    st.divider(); st.subheader(f"Because you like “{q['name']}”")
    c1, c2 = st.columns(2)
    alpha = c1.slider("Content similarity weight (vs. quality)", 0.0, 1.0, 0.7, 0.1)
    km = c2.slider("Max distance (km)", 1, 50, 25)
    sim = rec.similar(st.session_state.sel, 8, km, alpha)
    for _, r in sim.iterrows():
        why = ", ".join(r.why) if r.why else "similar category mix"
        st.markdown(f"**{r['name']}** — {r.stars:.1f}★ ({r.review_count:,}) · {r.distance_km:.1f} km · similarity {r.similarity:.2f}  \n"
                    f"<span class='note'>Why: shares *{why}*; score = {alpha:.1f}·similarity + {1-alpha:.1f}·normalised weighted rating = {r.score:.3f}</span>", unsafe_allow_html=True)
st.markdown('<p class="note">Method: TF-IDF over categories + attribute tags, cosine similarity, distance filter, blended with quality. '
            'The blend weight is a transparent design choice (adjustable above), not a validated optimum. Offline ranking metrics are reported by <code>scripts/evaluate_recommender.py</code> when review data is available.</p>', unsafe_allow_html=True)
