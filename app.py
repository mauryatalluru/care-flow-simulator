"""
Care Flow Simulator - Streamlit app entry point.
Educational simulation of a mental health clinic patient journey funnel.
"""

import math
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from simulator import simulate_funnel
from charts import funnel_chart, dropoff_chart


st.set_page_config(page_title="Care Flow Simulator", layout="wide")

st.title("Care Flow Simulator")
st.caption("Patient journey funnel for an advanced mental health clinic (Radial-inspired model)")

# Sidebar controls
with st.sidebar:
    st.header("Controls")

    st.subheader("A) Top-of-funnel")
    monthly_visitors = st.slider(
        "Monthly website visitors",
        min_value=100,
        max_value=20000,
        value=5000,
        step=100,
        key="top_visitors",
    )
    booking_rate = st.slider(
        "Consultation booking rate (%)",
        min_value=0,
        max_value=100,
        value=20,
        step=1,
        key="top_booking",
    )

    st.subheader("B) Insurance and speed")
    approval_time_days = st.slider(
        "Insurance approval time (days)",
        min_value=1,
        max_value=30,
        value=10,
        step=1,
        key="ins_time",
    )
    approval_rate = st.slider(
        "Insurance approval rate (%)",
        min_value=0,
        max_value=100,
        value=70,
        step=1,
        key="ins_rate",
    )

    st.subheader("C) Scheduling and adherence")
    days_to_first = st.slider(
        "Days from approval to first session",
        min_value=0,
        max_value=21,
        value=5,
        step=1,
        key="sched_days_first",
    )
    missed_rate = st.slider(
        "Missed session rate (%)",
        min_value=0,
        max_value=50,
        value=15,
        step=1,
        key="sched_missed",
    )
    course_length = st.slider(
        "Typical course length (sessions)",
        min_value=10,
        max_value=40,
        value=30,
        step=1,
        key="sched_course",
    )
    avg_sessions_week = st.slider(
        "Average sessions per week",
        min_value=1.0,
        max_value=7.0,
        value=5.0,
        step=0.5,
        key="sched_avg_week",
    )

    st.subheader("D) Capacity")
    machines = st.slider(
        "Machines available",
        min_value=1,
        max_value=20,
        value=4,
        step=1,
        key="cap_machines",
    )
    op_hours = st.slider(
        "Operating hours per day",
        min_value=4,
        max_value=16,
        value=8,
        step=1,
        key="cap_hours",
    )
    days_open = st.slider(
        "Days open per week",
        min_value=3,
        max_value=7,
        value=5,
        step=1,
        key="cap_days",
    )
    session_mins = st.slider(
        "Avg session duration (minutes)",
        min_value=10,
        max_value=60,
        value=20,
        step=5,
        key="cap_session",
    )
    buffer_mins = st.slider(
        "Buffer time (minutes)",
        min_value=0,
        max_value=30,
        value=10,
        step=5,
        key="cap_buffer",
    )

params = {
    "monthly_visitors": monthly_visitors,
    "consultation_booking_rate_pct": booking_rate,
    "insurance_approval_time_days": approval_time_days,
    "insurance_approval_rate_pct": approval_rate,
    "days_from_approval_to_first_session": days_to_first,
    "missed_session_rate_pct": missed_rate,
    "typical_course_length_sessions": course_length,
    "avg_sessions_per_week": avg_sessions_week,
    "machines_available": machines,
    "operating_hours_per_day": op_hours,
    "days_open_per_week": days_open,
    "avg_session_duration_minutes": session_mins,
    "buffer_time_minutes": buffer_mins,
}

result = simulate_funnel(params)

# Top row: 5 metrics
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("Total consultations", result["consults"])
with col2:
    st.metric("Approvals", result["approvals"])
with col3:
    st.metric("Starts", result["starts"])
with col4:
    st.metric("Completions", result["completes"])
with col5:
    cr = result["completion_rate"]
    st.metric("Completion rate", f"{cr * 100:.1f}%")

# Second row: 2 charts
st.subheader("Funnel and Drop-off")
ch_col1, ch_col2 = st.columns(2)
counts_dict = {
    "visitors": result["visitors"],
    "consults": result["consults"],
    "approvals": result["approvals"],
    "starts": result["starts"],
    "completes": result["completes"],
}
with ch_col1:
    fig_funnel = funnel_chart(counts_dict)
    st.pyplot(fig_funnel)
    plt.close(fig_funnel)
with ch_col2:
    fig_dropoff = dropoff_chart(result["dropoff_rates"])
    st.pyplot(fig_dropoff)
    plt.close(fig_dropoff)

# Third row: Momentum Risk + Capacity
st.subheader("Risk and Utilization")
pan_col1, pan_col2 = st.columns(2)
with pan_col1:
    st.markdown("**Momentum Risk Score**")
    risk = result["momentum_risk_score"]
    st.metric("Score", f"{risk:.1f} / 100")
    st.markdown("- Higher when insurance approval takes longer than 10 days")
    st.markdown("- Higher when time from approval to first session exceeds 5 days")
    st.markdown("- Higher when missed session rate increases")

with pan_col2:
    st.markdown("**Capacity & Utilization**")
    st.metric("Clinic Utilization", f"{result['utilization_pct']:.1f}%")
    st.caption(f"Capacity: {result['capacity_sessions_per_week']:.0f} sessions/week")
    st.caption(f"Required: {result['required_sessions_per_week']:.1f} sessions/week")
    util = result["utilization_pct"]
    if util > 110:
        st.error("CRITICAL: Utilization > 110%. Capacity severely exceeded.")
    elif util > 85:
        st.warning("WARNING: Utilization > 85%. Consider expanding capacity.")

# Fourth row: Download
st.subheader("Export")
export_df = pd.DataFrame(
    [
        {"Stage": "Website Visitors", "Count": result["visitors"]},
        {"Stage": "Consultations", "Count": result["consults"]},
        {"Stage": "Insurance Approved", "Count": result["approvals"]},
        {"Stage": "Treatment Started", "Count": result["starts"]},
        {"Stage": "Treatment Completed", "Count": result["completes"]},
    ]
)
metrics_df = pd.DataFrame(
    [
        {"Metric": "Completion Rate", "Value": result["completion_rate"]},
        {"Metric": "Momentum Risk Score", "Value": result["momentum_risk_score"]},
        {"Metric": "Utilization %", "Value": result["utilization_pct"]},
        {"Metric": "Capacity sessions/week", "Value": result["capacity_sessions_per_week"]},
        {"Metric": "Required sessions/week", "Value": result["required_sessions_per_week"]},
    ]
)
combined = pd.concat([export_df, pd.DataFrame([{}]), metrics_df], ignore_index=True)
csv = combined.to_csv(index=False)
st.download_button(
    "Download CSV",
    data=csv,
    file_name="care_flow_simulation.csv",
    mime="text/csv",
    key="download_csv",
)

# Self-check
with st.expander("Self-check", expanded=False):
    errors = []
    v, c, a, s, cp = result["visitors"], result["consults"], result["approvals"], result["starts"], result["completes"]
    if v < 0 or c < 0 or a < 0 or s < 0 or cp < 0:
        errors.append("All stage counts must be >= 0.")
    cr = result["completion_rate"]
    if not (0 <= cr <= 1):
        errors.append("Completion rate must be between 0 and 1.")
    util = result["utilization_pct"]
    if isinstance(util, float) and math.isnan(util):
        errors.append("Utilization must not be NaN.")
    risk = result["momentum_risk_score"]
    if not (0 <= risk <= 100):
        errors.append("Momentum risk score must be between 0 and 100.")
    if errors:
        for e in errors:
            st.error(e)
    else:
        st.success("All checks passed.")

st.divider()
st.caption("Educational simulation only. Not medical advice.")
