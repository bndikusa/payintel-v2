import sqlite3
import pandas as pd
import streamlit as st

st.title("PayIntel Dashboard")

conn = sqlite3.connect("payintel.db")
df = pd.read_sql("SELECT DISTINCT * FROM matches", conn)

total = len(df)
flagged = int(df["needs_review"].sum())
st.metric("Payments processed", total)
st.metric("Need a person to check", flagged)
st.metric("Auto-approved", total - flagged)

st.subheader("All matches")
st.dataframe(df)

st.subheader("Review list")
st.dataframe(df[df["needs_review"] == 1])

st.subheader("Match distance (lower is better)")
st.bar_chart(df.set_index("payment")["distance"])