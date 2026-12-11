import json
import pandas as pd, streamlit as st
from utils import setup, meta, MODELS, MARTS
setup("Quality & models", "🧪")
st.title("Data quality, model cards and limitations")
m = meta()
st.subheader("Data quality (business file)")
c = st.columns(4)
c[0].metric("Raw rows", f"{m.get('rows_raw', 0):,}"); c[1].metric("After cleaning", f"{m.get('rows_clean', 0):,}")
c[2].metric("Dropped", f"{m.get('dropped', 0):,}"); c[3].metric("Reviews in business file", f"{m.get('n_reviews_in_business_file', 0):,}")
st.markdown("""
- Removed `XMS` (Liverpool, UK mislabeled as a US state) and duplicate (name, address, city, state) rows; cities title-cased/trimmed.
- States with < 100 businesses are excluded from state comparisons; categories with < 30 businesses from category rankings.
- Business `review_count` is a snapshot and does **not** match the review file exactly (notebook audit: only ~55% of businesses match). Review-level analyses use `review.json`.
- Ratings are business-level averages; Yelp open data is a curated sample, **not** a census of US businesses.
""")
st.subheader("Sentiment model card")
p = MODELS / "sentiment_model_card.json"
if p.exists():
    mc = json.loads(p.read_text())
    a = st.columns(3); a[0].metric("Accuracy", f"{mc['accuracy']:.3f}"); a[1].metric("Macro-F1", f"{mc['macro_f1']:.3f}"); a[2].metric("Test reviews", f"{mc['n_test']:,}")
    st.caption(mc["split"] + " · " + mc["note"])
    st.dataframe(pd.DataFrame(mc["per_class"]).T, width="stretch")
    st.dataframe(pd.DataFrame(mc["confusion_matrix"], index=mc["labels"], columns=mc["labels"]), width="stretch")
else:
    st.info("Model card appears here after `scripts/train_sentiment.py` runs.")
st.subheader("Responsible use")
st.markdown("""
- **Not a ranking of ‘truth’**: ratings reflect reviewers, who skew toward extremes.
- **Bias**: popular cities/categories have more data; small groups are shrunk toward the mean on purpose.
- **Recommender**: content-based, no personal data, no user profiling; transparent explanations; blend weight is a design choice.
- **Sentiment**: trained on star-derived labels; sarcasm and mixed reviews are hard (neutral recall is low).
""")
