import streamlit as st, plotly.express as px, pandas as pd
from utils import sentiment_model, style, header, how, RED, TEAL
from yelp_dss.sentiment import vader_scores, vader_label, vader_word_contrib, explain_linear

header("Smart tools", "How does this review sound?", "Paste a review and see whether it is positive, neutral or negative — and which words tipped the balance.")
EX = {"😍 Happy customer": "The pasta was fantastic and the staff were friendly. Great atmosphere, we will definitely come back!",
      "😡 Unhappy customer": "Terrible service. We waited over an hour and the food was cold. Never again.",
      "🤔 Mixed feelings": "The food was delicious but the wait was awful and the prices are too high."}
ch = st.radio("Start from an example, or write your own", list(EX) + ["✍️ Write my own"], horizontal=True)
text = st.text_area("Review", EX.get(ch, ""), height=120, placeholder="Type or paste a review…")
if not text.strip():
    st.stop()
EMOJI = {"positive": "😊 Positive", "neutral": "😐 Neutral", "negative": "😞 Negative"}
pipe = sentiment_model()
c1, c2 = st.columns(2)
with c1:
    v = vader_scores(text); lab = vader_label(v["compound"])
    st.markdown("##### Quick read")
    st.metric("Overall feeling", EMOJI[lab], f"{v['compound']:+.2f} on a −1 to +1 scale", delta_color="off")
    w = vader_word_contrib(text)
    if w:
        d = pd.DataFrame(w, columns=["Word", "Effect"]).sort_values("Effect")
        d["Direction"] = d.Effect.map(lambda x: "Positive" if x > 0 else "Negative")
        f = px.bar(d, x="Effect", y="Word", orientation="h", color="Direction", color_discrete_map={"Positive": TEAL, "Negative": RED}, title="Words that shaped the result")
        f.update_traces(marker_cornerradius=5); f.update_yaxes(title=None); f.update_layout(showlegend=False)
        st.plotly_chart(style(f, 80 + 32 * len(d)), width="stretch")
with c2:
    st.markdown("##### Trained on Yelp reviews")
    if pipe is None:
        st.info("This view is being prepared and will appear here shortly.")
    else:
        e = explain_linear(pipe, text)
        st.metric("Predicted feeling", EMOJI.get(e["pred"], e["pred"]), f"{max(e['proba'])*100:.0f}% confident", delta_color="off")
        pr = pd.DataFrame({"Feeling": [EMOJI.get(c, c) for c in e["classes"]], "Probability (%)": [round(p * 100, 1) for p in e["proba"]]})
        f = px.bar(pr, x="Probability (%)", y="Feeling", orientation="h", color_discrete_sequence=[RED])
        f.update_traces(marker_cornerradius=5); f.update_yaxes(title=None); f.update_xaxes(range=[0, 100])
        st.plotly_chart(style(f, 190), width="stretch")
        if e["terms"]:
            d = pd.DataFrame(e["terms"], columns=["Word or phrase", "Effect"]).sort_values("Effect")
            d["Direction"] = d.Effect.map(lambda x: "Supports this result" if x > 0 else "Pushes against it")
            f = px.bar(d, x="Effect", y="Word or phrase", orientation="h", color="Direction",
                       color_discrete_map={"Supports this result": TEAL, "Pushes against it": RED}, title="What drove this prediction")
            f.update_traces(marker_cornerradius=5); f.update_yaxes(title=None)
            st.plotly_chart(style(f, 80 + 32 * len(d)), width="stretch")
st.caption("Tip: mixed reviews (good food, bad service) are the hardest to judge — neutral is the toughest class for both readers.")
how("""**Quick read** uses a dictionary of words with known positive or negative strength, so you can see every word's effect.
**Trained on Yelp reviews** is a model that learned from hundreds of thousands of real reviews (reviews of 1–2★ counted as negative, 3★ neutral, 4–5★ positive). Each bar shows exactly how much a word or phrase pushed the prediction, so nothing is a black box.""")
