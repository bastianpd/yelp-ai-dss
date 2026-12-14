import streamlit as st
from utils import recommender, header, stars_html

header("Smart tools", "Find a place you'll love", "Filter like an online store — then ask for “more places like this one”, with the reasons why.")
rec = recommender(); b = rec.b
states = sorted(b.state.unique())
r1 = st.columns([1, 1.3, 1.6, 1])
state = r1[0].selectbox("State", states, index=states.index("PA") if "PA" in states else 0)
cities = b[b.state == state].city.value_counts()
city = r1[1].selectbox("City", list(cities.index[:200]))
cats = b[(b.state == state) & (b.city == city)].categories_list.explode().value_counts()
cat = r1[2].selectbox("What are you looking for?", ["Anything"] + list(cats.index[:80]))
sort = r1[3].selectbox("Sort by", ["best", "reviews", "stars"], format_func={"best": "Best overall", "reviews": "Most reviewed", "stars": "Highest rating"}.get)
r2 = st.columns([1.3, 1.3, 1.4])
min_stars = r2[0].slider("Minimum rating", 1.0, 5.0, 3.5, 0.5)
min_rev = r2[1].slider("Minimum reviews", 0, 500, 20, 10, help="More reviews = more trustworthy rating.")
price = r2[2].multiselect("Price", [1, 2, 3, 4], format_func=lambda x: "$" * x)

res = rec.search(state, city, None if cat == "Anything" else cat, min_stars, min_rev, price or None, True, sort, 24)
st.markdown(f"**{len(res)} places** in {city}, {state}" + (f" · {cat}" if cat != "Anything" else ""))
if res.empty:
    st.warning("Nothing matches yet — try lowering the minimum rating or reviews.")
st.session_state.setdefault("sel", None)
cols = st.columns(3)
for i, (_, r) in enumerate(res.iterrows()):
    with cols[i % 3]:
        pills = "".join(f'<span class="pill">{c}</span>' for c in r.categories_list[:2])
        pr = f' · {"$" * int(r.price_range)}' if r.price_range == r.price_range else ""
        top = '<span class="badge">Top pick</span>' if i == 0 and sort == "best" else ""
        st.markdown(f'<div class="shop"><span class="score">{r.weighted_rating:.1f}</span><h4>{r["name"]}{top}</h4>'
                    f'<span class="stars">{stars_html(r.stars)}</span> <span class="meta">{r.stars:.1f} · {r.review_count:,} reviews{pr}</span><br>{pills}</div>', unsafe_allow_html=True)
        if st.button("More like this", key=r.business_id, width="stretch"):
            st.session_state.sel = r.business_id

if st.session_state.sel and st.session_state.sel in rec.idx:
    q = b.iloc[rec.idx[st.session_state.sel]]
    st.divider()
    st.subheader(f"Because you liked {q['name']}")
    c1, c2 = st.columns(2)
    alpha = c1.slider("Similar kind of place  ⟷  Best rated", 0.0, 1.0, 0.7, 0.1, help="Left: favour places with the same type of offering. Right: favour the best-rated nearby places.")
    km = c2.slider("Within (km)", 1, 50, 25)
    sim = rec.similar(st.session_state.sel, 6, km, alpha)
    cc = st.columns(3)
    for i, (_, r) in enumerate(sim.iterrows()):
        why = "".join(f'<span class="pill match">✓ {w}</span>' for w in r.why) or '<span class="pill match">✓ similar mix of categories</span>'
        with cc[i % 3]:
            st.markdown(f'<div class="shop"><span class="score">{r.similarity*100:.0f}%</span><h4>{r["name"]}</h4>'
                        f'<span class="stars">{stars_html(r.stars)}</span> <span class="meta">{r.stars:.1f} · {r.review_count:,} reviews · {r.distance_km:.1f} km away</span><br>'
                        f'<span class="meta">Why it matches:</span><br>{why}</div>', unsafe_allow_html=True)
st.caption("Recommendations are based on what each place offers and how it is rated — no personal data is used.")
with st.expander("How we calculated this"):
    st.markdown("""**Best overall** ranks places by a fair rating score that takes the number of reviews into account — a 4.5★ place with 3,000 reviews outranks a 5★ place with 3.
‘More like this’ compares the categories and features of places (such as price range, outdoor seating or delivery), keeps only places nearby, and blends that match with quality using the slider.
The percentage is how closely the offering matches; the green tags are the shared features behind the match.""")
