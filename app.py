import streamlit as st
import pandas as pd
from openops.planner import calculate_plan, validate_split, sample_data

st.set_page_config(page_title="OpenOps Planner", page_icon="📦", layout="wide")
st.title("📦 OpenOps Planner")
st.caption("Open-source warehouse capacity and workforce planning — independent, synthetic-data toolkit.")

with st.sidebar:
    st.header("Planning assumptions")
    utr_share = st.slider("UTR volume share (%)", 0, 100, 85)
    otr_share = 100 - utr_share
    st.caption(f"OTR share: {otr_share}%")
    efficiency = st.number_input("Units per person per hour", min_value=1.0, value=100.0, step=5.0)
    hours = st.number_input("Productive hours per shift", min_value=0.5, value=7.5, step=0.5)
    buffer = st.number_input("Forecast buffer (%)", min_value=0.0, value=5.0, step=1.0)
    st.caption("Use assumptions appropriate to your operation. These are examples, not industry standards.")

st.subheader("1. Input operational data")
st.write("Upload a CSV with `date`, `forecast_volume`, `w1_volume`, and `available_hc` columns. Optional columns: `utr_volume`, `otr_volume`, `absences`.")
uploaded = st.file_uploader("Upload planning CSV", type=["csv"])
if uploaded:
    data = pd.read_csv(uploaded)
else:
    st.info("Showing example data. Upload your own CSV to analyse a plan.")
    data = sample_data()

st.dataframe(data, use_container_width=True)

required = {"forecast_volume", "w1_volume", "available_hc"}
if not required.issubset(data.columns):
    st.error(f"Missing required columns: {', '.join(sorted(required - set(data.columns)))}")
    st.stop()

st.subheader("2. Capacity analysis")
result = calculate_plan(
    data,
    utr_share=utr_share / 100,
    efficiency=efficiency,
    productive_hours=hours,
    buffer=buffer / 100,
)
total_forecast = result["forecast_volume"].sum()
total_required = result["required_hc"].sum()
total_available = result["available_hc"].sum()
gap = total_available - total_required

c1, c2, c3, c4 = st.columns(4)
c1.metric("Forecast volume", f"{total_forecast:,.0f}")
c2.metric("Required HC", f"{total_required:,.1f}")
c3.metric("Available HC", f"{total_available:,.1f}")
c4.metric("HC surplus / gap", f"{gap:+,.1f}", delta=f"{gap:+,.1f}")

st.dataframe(result.round(2), use_container_width=True)

st.subheader("3. Split validation")
if {"utr_volume", "otr_volume"}.issubset(data.columns):
    split = validate_split(data["utr_volume"].sum(), data["otr_volume"].sum(), utr_share)
    st.write(f"Actual split: **{split['actual_utr_share']:.1f}% UTR / {split['actual_otr_share']:.1f}% OTR**")
    if split["matches"]:
        st.success(f"Actual split is within the ±{split['tolerance']:.1f} percentage-point tolerance.")
    else:
        st.warning(f"Split differs from the {utr_share}:{otr_share} target. UTR variance: {split['utr_variance_pp']:+.1f} percentage points.")
else:
    st.caption("Add `utr_volume` and `otr_volume` columns to validate the actual operational split.")

st.subheader("4. Export")
csv = result.to_csv(index=False).encode("utf-8")
st.download_button("Download analysis CSV", csv, "openops_capacity_analysis.csv", "text/csv")
st.caption("OpenOps Planner is an independent planning aid. Validate assumptions and outputs before operational use.")
