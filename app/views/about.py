import json
import pandas as pd, plotly.express as px, streamlit as st
from utils import meta, MODELS, MARTS, header, style, RED, TEAL, CORAL, tile

header("About", "Data & methods", "What is behind the numbers, how well the models perform, and what you should keep in mind.")
m = meta()
c = st.columns(4)
c[0].metric("Businesses in the file", f"{m.get('rows_raw', 0):,}"); c[1].metric("Used after cleaning", f"{m.get('rows_clean', 0):,}")
c[2].metric("Removed (duplicates, errors)", f"{m.get('dropped', 0):,}"); c[3].metric("Reviews counted", f"{m.get('n_reviews_in_business_file', 0):,}")
st.markdown("### Where the data comes from")
st.markdown("""The site is built on the **Yelp Open Dataset**: businesses, their ratings and millions of customer reviews from 2005 to 2022.
We cleaned it before analysing: duplicates and one mislabelled location were removed, city names were standardised, and we only compare places or categories that have enough businesses to be meaningful.
The dataset is a curated sample of Yelp, not every business in the country.""")
st.markdown("### How well do the models work?")
p = MODELS / "sentiment_model_card.json"
t1, t2 = st.tabs(["Review reader", "Place recommender"])
with t1:
    if p.exists():
        mc = json.loads(p.read_text())
        a = st.columns(3)
        a[0].metric("Correct on unseen reviews", f"{mc['accuracy']*100:.0f}%"); a[1].metric("Balanced score (macro F1)", f"{mc['macro_f1']:.2f}"); a[2].metric("Reviews used for testing", f"{mc['n_test']:,}")
        rows = {k: {"Found (recall, %)": round(v["recall"] * 100, 1), "Right when it says so (precision, %)": round(v["precision"] * 100, 1)} for k, v in mc["per_class"].items()}
        df = pd.DataFrame(rows).T; df.index = [i.title() for i in df.index]
        st.dataframe(df, width="stretch")
        st.caption("Testing used businesses the model had never seen, so scores aren't inflated. Neutral reviews are the hardest to recognise — mixed opinions are subjective even for people.")
        cm = pd.DataFrame(mc["confusion_matrix"], index=[l.title() for l in mc["labels"]], columns=[l.title() for l in mc["labels"]])
        f = px.imshow(cm, text_auto=True, color_continuous_scale=["#FFF4EE", "#D32323"], labels=dict(x="Predicted", y="Actual", color="Reviews"))
        st.plotly_chart(style(f, 360), width="stretch")
    else:
        st.info("Performance details will appear here shortly.")
with t2:
    ev = MARTS / "recommender_eval.json"
    if ev.exists():
        e = json.loads(ev.read_text())
        names = {"popularity": "Simply recommend the best-rated places", "content": "Recommend places similar to what the user liked"}
        k = [x for x in next(iter(e.values())) if x.startswith("recall@")][0].split("@")[1]
        df = pd.DataFrame([{"Approach": names.get(a, a), f"Next liked place found in top {k} (%)": round(v[f"recall@{k}"] * 100, 1), "Users tested": v["n_users"]} for a, v in e.items()])
        st.dataframe(df, hide_index=True, width="stretch")
        st.caption("We hid each user's most recent liked place and checked whether each approach would have suggested it, within the same city.")
    else:
        st.info("Performance details will appear here shortly.")
st.markdown("### Good to know")
x = st.columns(3)
with x[0]: tile("balance", "Fair comparisons", "Small groups are gently pulled toward the average so a few extreme ratings can’t distort rankings.")
with x[1]: tile("travel_explore", "Patterns, not causes", "We show how things relate. Why they relate needs more than ratings can tell.")
with x[2]: tile("lock", "No personal data", "Recommendations use only business information — no user profiles or tracking.")
st.caption("This is an independent project using the Yelp Open Dataset and is not affiliated with Yelp. Methods and code are open in the project repository.")
