"""Streamlit dashboard entry point with sidebar navigation."""

from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="Wireless AI Benchmark",
    page_icon="📡",
    layout="wide",
)

st.sidebar.title("📡 Wireless AI Benchmark")

page = st.sidebar.radio(
    "Navigate",
    ["Leaderboard", "Task Explorer", "Model Detail", "Run Benchmark"],
)

if page == "Leaderboard":
    from src.dashboard.pages.leaderboard import render
    render()
elif page == "Task Explorer":
    from src.dashboard.pages.task_explorer import render
    render()
elif page == "Model Detail":
    from src.dashboard.pages.model_detail import render
    render()
elif page == "Run Benchmark":
    from src.dashboard.pages.run_benchmark import render
    render()
