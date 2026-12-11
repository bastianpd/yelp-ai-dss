import json
import streamlit as st, plotly.express as px, pandas as pd
from utils import setup, sentiment_model, MODELS, RED, GREEN
from yelp_dss.sentiment import vader_scores, vader_label, vader_word_contrib, explain_linear, global_terms
setup("Sentiment + XAI", "💬")
st.title("Sentiment analysis with explanations")
EX = {"Positive": "The pasta was fantastic and the staff were friendly. Great atmosphere, we will definitely come back!",
      "Negative": "Terrible service. We waited over an hour and the food was cold. Never again.",
      "Mixed": "The food was delicious but the wait was awful and the prices are too high."}
ch = st.radio("Try an example or write your own", list(EX) + ["Custom"], horizontal=True)
text = st.text_area("Review text", EX.get(ch, ""), height=130)
if not text.strip(): st.stop()
c1, c2 = st.columns(2)
with c1:
    st.subheader("VADER (lexicon baseline)")
    v = vader_scores(text); st.metric("Compound", f"{v['compound']:+.2f}", vader_label(v["compound"]))
    w = vader_word_contrib(text)
    if w:
        d = pd.DataFrame(w, columns=["word", "score"])
        st.plotly_chart(px.bar(d, x="score", y="word", orientation="h", color=d.score > 0,
                               color_discrete_map={True: GREEN, False: RED}).update_layout(showlegend=False, height=320), width="stretch")
with c2:
    st.subheader("TF-IDF + Logistic Regression")
    pipe = sentiment_model()
    if pipe is None:
        st.info("Trained model not found. Run `python scripts/train_sentiment.py --sample review_sample.parquet` (Colab runner provided) and commit `models/sentiment_tfidf_logreg.joblib`.")
    else:
        e = explain_linear(pipe, text)
        st.metric("Prediction", e["pred"], f"p={max(e['proba']):.2f}")
        st.plotly_chart(px.bar(x=e["classes"], y=e["proba"], labels={"x": "", "y": "probability"}).update_layout(height=200), width="stretch")
        if e["terms"]:
            d = pd.DataFrame(e["terms"], columns=["term", "contribution"])
            st.caption("Exact contribution of each term to the predicted class (tf-idf × coefficient).")
            st.plotly_chart(px.bar(d, x="contribution", y="term", orientation="h", color=d.contribution > 0,
                                   color_discrete_map={True: GREEN, False: RED}).update_layout(showlegend=False, height=320), width="stretch")
pipe = sentiment_model()
if pipe is not None:
    with st.expander("Global explanation: most predictive terms per class"):
        g = global_terms(pipe, 12); cols = st.columns(len(g))
        for col, (k, terms) in zip(cols, g.items()):
            col.markdown(f"**{k}**"); col.dataframe(pd.DataFrame(terms, columns=["term", "coef"]), hide_index=True)
st.markdown('<p class="note">Labels for training come from star ratings (weak supervision). The neutral class (3★) is the hardest – see the model card.</p>', unsafe_allow_html=True)
