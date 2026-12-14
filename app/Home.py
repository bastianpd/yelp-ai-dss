import streamlit as st
st.set_page_config(page_title="Yelp Insights", page_icon=":material/restaurant:", layout="wide")
import utils
utils.inject_css()

nav = st.navigation({
    "": [st.Page("views/home.py", title="Home", icon=":material/home:", default=True)],
    "Explore the market": [
        st.Page("views/categories.py", title="Top categories", icon=":material/category:", url_path="categories"),
        st.Page("views/geography.py", title="Cities & states", icon=":material/map:", url_path="places"),
        st.Page("views/volume.py", title="Popularity vs rating", icon=":material/trending_up:", url_path="popularity"),
        st.Page("views/trends.py", title="Rising & falling", icon=":material/show_chart:", url_path="trends")],
    "Smart tools": [
        st.Page("views/recommender.py", title="Find a place", icon=":material/storefront:", url_path="find"),
        st.Page("views/sentiment.py", title="Read a review", icon=":material/rate_review:", url_path="review")],
    "About": [st.Page("views/about.py", title="Data & methods", icon=":material/verified:", url_path="about")],
})
nav.run()
