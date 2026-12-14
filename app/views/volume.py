import streamlit as st, plotly.express as px, pandas as pd
from utils import mart, meta, L, pretty, table, style, header, takeaway, how, RED, CORAL

header("Explore the market", "Do popular places get better ratings?", "How the number of reviews a business has relates to the rating it earns.")
v, b, m = mart("volume"), mart("business"), meta()["volume"]


def strength(r):
    a = abs(r)
    return "almost no link" if a < .1 else "a weak link" if a < .3 else "a moderate link" if a < .5 else "a strong link"


lo, hi = v.iloc[0], v.iloc[-1]
takeaway(f"Across <i>all</i> businesses there is {strength(m['spearman_all'])}. But look closer: among businesses with 50+ reviews the picture is clear — "
         f"ratings climb from <b>{v[v.bin=='50-99'].mean_stars.iloc[0]:.2f}★</b> (50–99 reviews) to <b>{hi.mean_stars:.2f}★</b> ({hi.bin} reviews), and the share of poor ratings (2★ or less) drops to {hi.pct_1_2*100:.0f}%.")
k = st.columns(3)
k[0].metric("All businesses", strength(m["spearman_all"]).replace("a ", "").capitalize())
k[1].metric("Businesses with 50+ reviews", strength(m["spearman_ge50"]).replace("a ", "").capitalize())
k[2].metric("Businesses analysed", f"{m['n']:,}")
vp = pretty(v)
c1, c2 = st.columns(2)
f = px.bar(vp, x=L["bin"], y=L["mean_stars"], title="Average rating by number of reviews", color_discrete_sequence=[RED])
f.update_traces(marker_cornerradius=6); f.update_yaxes(range=[3, 4.2])
c1.plotly_chart(style(f, 380), width="stretch")
long = vp.melt(id_vars=L["bin"], value_vars=[L["pct_4plus"], L["pct_1_2"]], var_name="Group", value_name="Share (%)")
f = px.line(long, x=L["bin"], y="Share (%)", color="Group", markers=True, title="Happy vs unhappy businesses", color_discrete_sequence=["#1B998B", RED])
c2.plotly_chart(style(f, 380, "y"), width="stretch")
f = px.area(vp, x=L["bin"], y=L["std_stars"], title="Do reviewers agree more when there are more reviews?", color_discrete_sequence=[CORAL])
st.plotly_chart(style(f, 300), width="stretch")
st.caption("Lower values mean ratings are more consistent. Popular businesses have steadier, more predictable ratings.")

st.subheader("Look at individual businesses")
n = st.slider("Number of businesses to plot", 1000, 20000, 6000, 1000)
d = b.sample(min(n, len(b)), random_state=1)
f = px.scatter(pretty(d), x=L["review_count"], y=L["stars"], log_x=True, opacity=.18, color_discrete_sequence=[RED])
st.plotly_chart(style(f, 420), width="stretch")
with st.expander("Does it differ by state?"):
    bs = pd.DataFrame(m["by_state"]).sort_values("spearman")
    f = px.bar(pretty(bs), x=L["spearman"], y=L["state"], orientation="h", color_discrete_sequence=[RED])
    st.plotly_chart(style(f, 420), width="stretch")
    st.caption("Positive = places with more reviews tend to be rated higher in that state.")
how("""We compare each business's average rating with its number of reviews using a rank correlation (Spearman). It measures whether higher review counts go with higher ratings, regardless of the exact scale.
A value near zero overall does not mean “no relationship”: the pattern is not a straight line, so we also group businesses into review-count buckets.
Good places attract more reviews, and more reviews also make an average more stable — so this shows association, not cause. The dataset contains no business with fewer than 5 reviews.""")
