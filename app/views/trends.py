import streamlit as st, plotly.express as px
from utils import mart, meta, L, pretty, table, style, header, takeaway, how, RED, TEAL, MUTED

header("Explore the market", "Who is rising — and who is slipping?", "Businesses whose ratings in the last two years clearly differ from their earlier history.")
t = mart("trend_business")
if t is None:
    st.info("This view is being prepared and will appear here shortly."); st.stop()
rm = meta("review_meta")
cut = rm.get("cutoff_recent")
vc = t.trend.value_counts()
ok = int(vc.get("improving", 0) + vc.get("deteriorating", 0) + vc.get("stable", 0))
takeaway(f"Among {ok:,} businesses with enough reviews, <b>{int(vc.get('improving',0)):,}</b> are clearly improving and <b>{int(vc.get('deteriorating',0)):,}</b> are slipping since {cut}. "
         f"The rest are stable.")
k = st.columns(3)
k[0].metric("Rising 🚀", f"{int(vc.get('improving', 0)):,}"); k[1].metric("Slipping 📉", f"{int(vc.get('deteriorating', 0)):,}"); k[2].metric("Steady", f"{int(vc.get('stable', 0)):,}")
f = px.pie(names=[x.title() for x in ["improving", "stable", "deteriorating"]],
           values=[int(vc.get(x, 0)) for x in ["improving", "stable", "deteriorating"]], hole=.62,
           color_discrete_sequence=[TEAL, "#D9D2CD", RED])
f.update_layout(showlegend=True, legend=dict(orientation="v", x=1, y=.5)); f.update_traces(textinfo="percent")

c1, c2 = st.columns([1, 2])
c1.plotly_chart(style(f, 300), width="stretch")
with c2:
    st.markdown("##### Find businesses")
    a, b_, c = st.columns(3)
    kind = a.radio("Show", ["Rising", "Slipping"], horizontal=True)
    sel = b_.multiselect("State", sorted(t.state.dropna().unique()))
    minr = c.slider("Minimum reviews", 20, 500, 50)
key = "improving" if kind == "Rising" else "deteriorating"
d = t[(t.trend == key) & (t.n_reviews >= minr)]
if sel: d = d[d.state.isin(sel)]
d = d.sort_values("delta", ascending=(key == "deteriorating")).head(50)
if d.empty:
    st.warning("No businesses match these filters.")
else:
    table(d, ["name", "city", "state", "n_reviews", "earlier_mean", "recent_mean", "delta"], height=360)
    y = mart("trend_yearly")
    if y is not None:
        st.subheader("Zoom in on one business")
        names = (d.name + " — " + d.city + ", " + d.state).tolist()
        pick = st.selectbox("Business", names)
        z = y[y.business_id == d.iloc[names.index(pick)].business_id]
        if len(z):
            f = px.line(pretty(z), x=L["year"], y=L["mean_stars"], markers=True, color_discrete_sequence=[TEAL if key == "improving" else RED])
            f.update_yaxes(range=[1, 5])
            st.plotly_chart(style(f, 340), width="stretch")
sy = mart("sentiment_year")
if sy is not None:
    st.subheader("How reviewers' tone changed over the years")
    f = px.line(pretty(sy), x=L["year"], y=L["mean_compound"], markers=True, color_discrete_sequence=[RED])
    st.plotly_chart(style(f, 320), width="stretch")
    st.caption("Based on a 5% random sample of review texts. Higher = more positive wording.")
how(f"""For every business with at least 20 reviews we compare the average rating of the **last 24 months** (after {cut}) with everything before.
A business is called **rising** or **slipping** only if the change is at least 0.25★ *and* statistically reliable (not just random ups and downs).
Businesses without enough recent or earlier reviews are left out rather than guessed.""")
