import streamlit as st, plotly.express as px
from utils import setup, mart
setup("Geography", "🗺️")
st.title("2 · How does satisfaction vary across cities and states?")
state, city = mart("state"), mart("city")
tab1, tab2 = st.tabs(["States", "Cities"])
with tab1:
    s = state[state.usable]
    st.caption("Only states with ≥100 businesses are shown (the others have too few businesses for a meaningful average). 'XMS' (Liverpool, UK) was removed as a data-quality error.")
    f = px.bar(s.sort_values("mean_stars"), x="mean_stars", y="state", orientation="h", color="pct_1_2",
               color_continuous_scale="Reds", hover_data=["n_businesses", "total_reviews", "pct_4plus"],
               labels={"mean_stars": "Mean stars", "pct_1_2": "% businesses ≤2★"})
    f.update_xaxes(range=[3.2, 4.1]); f.update_layout(height=480)
    st.plotly_chart(f, width="stretch")
    st.dataframe(s[["state", "n_businesses", "total_reviews", "mean_stars", "review_weighted_stars", "pct_4plus", "pct_1_2"]].sort_values("mean_stars", ascending=False),
                 width="stretch", hide_index=True)
with tab2:
    c1, c2 = st.columns(2)
    st_sel = c1.multiselect("State", sorted(city[city.usable].state.unique()), default=["PA", "FL", "NV", "AZ", "LA", "TN"])
    min_n = c2.slider("Min. businesses per city", 50, 1000, 100, 50)
    d = city[(city.n_businesses >= min_n) & city.state.isin(st_sel)]
    d = d.assign(label=d.city + ", " + d.state)
    f = px.scatter_map(d, lat="lat", lon="lon", size="n_businesses", color="shrunk_stars", hover_name="label",
                       color_continuous_scale="RdYlGn", range_color=(3.3, 4.0), zoom=3, height=520,
                       hover_data=["mean_stars", "n_businesses", "pct_4plus"], map_style="carto-positron")
    st.plotly_chart(f, width="stretch")
    a, b = st.columns(2)
    a.markdown("**Highest-rated cities**"); a.dataframe(d.sort_values("shrunk_stars", ascending=False).head(10)[["label", "n_businesses", "mean_stars", "pct_4plus"]], hide_index=True, width="stretch")
    b.markdown("**Lowest-rated cities**"); b.dataframe(d.sort_values("shrunk_stars").head(10)[["label", "n_businesses", "mean_stars", "pct_4plus"]], hide_index=True, width="stretch")
st.markdown('<p class="note">Differences between states are driven partly by business mix (e.g. restaurant share) and by the sampling of the Yelp open dataset (not a census). Treat as descriptive, not causal.</p>', unsafe_allow_html=True)
