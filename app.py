import streamlit as st

from model import TARGET, alert_counts, evaluate

st.set_page_config(page_title="ShiftCheck | Alert review", layout="wide")
st.title("ShiftCheck")
st.write("Explore how a maintenance alert threshold performs on simulated machine readings.")
test, ap = st.cache_data(evaluate)()
threshold = st.slider("Alert when the model score reaches", 0.0, 1.0, 0.35, 0.01)
tn, fp, fn, tp = alert_counts(test, threshold)
for column, label, count in zip(st.columns(3), ["Failures caught", "Missed failures", "False alarms"], [tp, fn, fp]):
    column.metric(label, int(count))

st.caption(f"{tp + fp} alerts across {len(test):,} held-out readings. The dataset labels {tp + fn} as failures.")
st.subheader("Review individual readings")
view = test.assign(Alert=test["Score"] >= threshold)
choice = st.radio("Show readings", ["All alerts", "Missed failures", "All readings"], horizontal=True)
if choice == "All alerts":
    view = view[view.Alert]
elif choice == "Missed failures":
    view = view[(~view.Alert) & (view[TARGET] == 1)]
st.dataframe(view[["UDI", "Type", "Rotational speed [rpm]", "Torque [Nm]", "Tool wear [min]", "Score", "Alert", TARGET]].sort_values("Score", ascending=False), hide_index=True)
st.subheader("How the evaluation works")
st.write(f"The model trains on the first 8,000 rows in record-ID order and scores the final 2,000. Average precision is {ap:.3f}; the failure prevalence baseline is {test[TARGET].mean():.3f}.")
st.caption("Scores classify failure at the recorded operating point. The dataset supplies no future failure times. Exploring thresholds on this split is descriptive and requires fresh data before field use.")
st.markdown("[AI4I 2020 Predictive Maintenance Dataset · S. Matzka · UCI](https://doi.org/10.24432/C5HS5C)")
