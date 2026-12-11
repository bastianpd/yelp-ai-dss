import streamlit as st, plotly.express as px
from utils import setup, mart, meta, RED
setup("Volume vs rating", "📈")
st.title("3 · Is there a relationship between review volume and rating?")
v, b, m = mart("volume"), mart("business"), meta()["volume"]
c = st.columns(3)
c[0].metric("Spearman ρ (all businesses)", f"{m['spearman_all']:.3f}")
c[1].metric("Spearman ρ (≥50 reviews)", f"{m['spearman_ge50']:.3f}")
c[2].metric("Businesses", f"{m['n']:,}")
f = px.bar(v, x="bin", y="mean_stars", hover_data=["n_businesses", "median_stars", "pct_4plus", "pct_1_2"],
           color_discrete_sequence=[RED], title="Mean business rating by review-count bucket")
f.update_yaxes(range=[3, 4.2]); st.plotly_chart(f, width="stretch")
cols = st.columns(2)
f2 = px.line(v, x="bin", y=["pct_4plus", "pct_1_2"], markers=True, title="Share of businesses ≥4★ and ≤2★ by bucket")
cols[0].plotly_chart(f2, width="stretch")
f3 = px.line(v, x="bin", y="std_stars", markers=True, title="Rating dispersion shrinks with volume (std of stars)") if "std_stars" in v else None
cols[1].plotly_chart(f3, width="stretch")
st.subheader("Explore businesses")
s = st.slider("Sample size", 1000, 20000, 6000, 1000)
d = b.sample(min(s, len(b)), random_state=1)
st.plotly_chart(px.scatter(d, x="review_count", y="stars", log_x=True, opacity=.25,
                           color_discrete_sequence=[RED]), width="stretch")
st.subheader("Within-state correlation")
bs = __import__("pandas").DataFrame(m["by_state"]).sort_values("spearman")
st.dataframe(bs, hide_index=True, width="stretch")
st.markdown('<p class="note"><b>Reading guide.</b> Spearman ρ is rank-based, so it is robust to the heavily skewed review counts. '
            'An overall ρ near zero does not mean “no relationship”: the pattern is <b>non-monotonic</b> – look at the buckets. '
            'Among businesses with ≥50 reviews the rating rises steadily with volume and the dispersion collapses (popular places are consistently good, or they would not stay popular); '
            'below 50 reviews the relation is flat/U-shaped and noisy. The dataset contains no business with fewer than 5 reviews. Correlation ≠ causation: '
            'good places attract more reviews <i>and</i> more reviews stabilise the average.</p>', unsafe_allow_html=True)
