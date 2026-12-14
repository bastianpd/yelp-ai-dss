import streamlit as st, plotly.express as px
from utils import mart, L, pretty, table, style, header, takeaway, how, RED

header("Explore the market", "Where are customers happiest?", "Compare states and cities on average rating, and spot the places that stand out.")
state, city = mart("state"), mart("city")
tab1, tab2 = st.tabs(["States", "Cities on the map"])
with tab1:
    s = state[state.usable].sort_values("mean_stars", ascending=False)
    takeaway(f"<b>{s.iloc[0].state}</b> has the happiest customers ({s.iloc[0].mean_stars:.2f}★) and <b>{s.iloc[-1].state}</b> the least ({s.iloc[-1].mean_stars:.2f}★). "
             f"We only compare the {len(s)} states with at least 100 businesses.")
    sp = pretty(s)
    f = px.bar(sp.sort_values(L["mean_stars"]), x=L["mean_stars"], y=L["state"], orientation="h", color=L["pct_1_2"],
               color_continuous_scale=["#FFD9CC", "#D32323"], hover_data=[L["n_businesses"], L["total_reviews"], L["pct_4plus"]])
    f.update_traces(marker_cornerradius=6); f.update_xaxes(range=[3.2, 4.1]); f.update_yaxes(title=None)
    f.update_coloraxes(colorbar_title="Rated 2★<br>or less (%)")
    st.plotly_chart(style(f, 480), width="stretch")
    with st.expander("See all the numbers"):
        table(s, ["state", "n_businesses", "total_reviews", "mean_stars", "pct_4plus", "pct_1_2"])
with tab2:
    c1, c2 = st.columns([2, 1])
    sts = sorted(city[city.usable].state.unique())
    pick = c1.multiselect("States to show", sts, default=[x for x in ["PA", "FL", "NV", "AZ", "LA", "TN"] if x in sts])
    min_n = c2.slider("Minimum businesses per city", 50, 1000, 100, 50)
    d = city[(city.n_businesses >= min_n) & city.state.isin(pick)].copy()
    if d.empty:
        st.warning("No cities match these filters. Try a lower minimum or more states.")
    else:
        d["label"] = d.city + ", " + d.state
        dp = pretty(d)
        f = px.scatter_map(dp, lat="lat", lon="lon", size=L["n_businesses"], color=L["shrunk_stars"], hover_name=L["label"],
                           color_continuous_scale=["#B81414", "#F4B942", "#1B998B"], range_color=(3.3, 4.0), zoom=3.2, size_max=28,
                           hover_data={"lat": False, "lon": False, L["n_businesses"]: True, L["mean_stars"]: ":.2f"}, map_style="carto-positron")
        f.update_coloraxes(colorbar_title="Rating (★)")
        st.plotly_chart(style(f, 520), width="stretch")
        x, y = st.columns(2)
        with x: st.markdown("**Happiest cities**"); table(d.sort_values("shrunk_stars", ascending=False).head(10), ["label", "n_businesses", "mean_stars", "pct_4plus"])
        with y: st.markdown("**Least happy cities**"); table(d.sort_values("shrunk_stars").head(10), ["label", "n_businesses", "mean_stars", "pct_4plus"])
how("""We average the star ratings of all businesses in each state or city. States with fewer than 100 businesses and cities below your chosen minimum are left out because their averages would be unreliable.
Map colours use the fair rating score, which softens the averages of small cities. A data entry error (a UK city labelled as a US state) was removed.
Differences between places also reflect the mix of businesses (for example more restaurants vs. services) and the way Yelp's open dataset was sampled, so read them as patterns, not causes.""")
