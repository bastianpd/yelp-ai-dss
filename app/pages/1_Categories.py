import streamlit as st, plotly.express as px
from utils import setup, mart, meta, RED
setup("Categories", "🏷️")
st.title("1 · Which categories show the highest customer satisfaction?")
cat = mart("category"); C = meta()["global_mean_stars"]
c1, c2, c3 = st.columns(3)
min_n = c1.slider("Min. businesses per category", 10, 500, 100, 10)
metric = c2.selectbox("Satisfaction metric", ["shrunk_stars", "mean_stars", "review_weighted_stars", "pct_4plus"],
                      format_func=lambda x: {"shrunk_stars": "Shrunk mean (Bayesian, recommended)", "mean_stars": "Plain mean of business stars",
                                             "review_weighted_stars": "Review-weighted mean", "pct_4plus": "% businesses ≥ 4★"}[x])
top = c3.slider("Show top/bottom N", 5, 30, 15)
d = cat[cat.n_businesses >= min_n]
st.caption(f"{len(d):,} categories pass the n≥{min_n} gate. Global mean = {C:.2f}★. Shrinkage pulls small categories toward the global mean so a few 5★ shops cannot top the ranking.")
a, b = st.columns(2)
for col, asc, title in [(a, False, "Highest"), (b, True, "Lowest")]:
    x = d.sort_values(metric, ascending=asc).head(top).iloc[::-1]
    f = px.bar(x, x=metric, y="category", orientation="h", hover_data=["n_businesses", "total_reviews", "mean_stars"],
               color_discrete_sequence=[RED if not asc else "#8a8a85"], title=f"{title} satisfaction")
    f.update_layout(height=34 * top + 120, margin=dict(l=0, r=0, t=40, b=0), yaxis_title=None)
    if metric != "pct_4plus": f.update_xaxes(range=[max(1, x[metric].min() - .3), 5])
    col.plotly_chart(f, width="stretch")
st.subheader("Satisfaction vs. size of category")
f = px.scatter(d, x="n_businesses", y=metric, size="total_reviews", hover_name="category", log_x=True, opacity=.6,
               color_discrete_sequence=[RED])
st.plotly_chart(f, width="stretch")
with st.expander("Table"):
    st.dataframe(d.sort_values(metric, ascending=False), width="stretch", hide_index=True)
st.markdown('<p class="note">Reading guide: ratings are business-level averages (stars as shown on Yelp). High-ranked categories are typically '
            'appointment-based services (wellness, photography); low-ranked ones are often transactional/utility services. '
            'This is descriptive – category and customer expectations are confounded.</p>', unsafe_allow_html=True)
