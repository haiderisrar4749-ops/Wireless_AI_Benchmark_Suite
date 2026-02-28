"""Model Detail page — per-model deep dive."""

from __future__ import annotations

import streamlit as st
import plotly.express as px
import pandas as pd

from src.pipeline.aggregator import load_all_reports, get_task_results_df, build_leaderboard


def render() -> None:
    st.header("Model Detail")

    reports = load_all_reports()
    if not reports:
        st.info("No evaluation reports found.")
        return

    leaderboard = build_leaderboard(reports)
    if leaderboard.empty:
        st.warning("No results available.")
        return

    models = leaderboard["model"].unique().tolist()
    selected = st.selectbox("Select Model", models)

    model_row = leaderboard[leaderboard["model"] == selected].iloc[0]

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Avg Score", f"{model_row['avg_score']:.3f}")
    col2.metric("Pass Rate", f"{model_row['pass_rate']:.1%}")
    col3.metric("Tasks Passed", f"{model_row['passed']}/{model_row['total_tasks']}")
    col4.metric("Avg Latency", f"{model_row['avg_latency']:.2f}s")

    # Category scores
    results_df = get_task_results_df(reports)
    model_results = results_df[results_df["model_name"] == selected]

    if not model_results.empty:
        st.subheader("Score by Category")
        cat_scores = model_results.groupby("category")["score"].mean().reset_index()
        fig_cat = px.bar(cat_scores, x="category", y="score", text_auto=".3f", color="category")
        fig_cat.update_layout(yaxis_range=[0, 1], showlegend=False)
        st.plotly_chart(fig_cat, use_container_width=True)

        st.subheader("Score by Difficulty")
        diff_scores = model_results.groupby("difficulty")["score"].mean().reset_index()
        fig_diff = px.bar(diff_scores, x="difficulty", y="score", text_auto=".3f", color="difficulty")
        fig_diff.update_layout(yaxis_range=[0, 1], showlegend=False)
        st.plotly_chart(fig_diff, use_container_width=True)

        st.subheader("Task Results")
        display_cols = ["task_id", "category", "task_type", "difficulty", "score", "passed", "feedback"]
        available = [c for c in display_cols if c in model_results.columns]
        st.dataframe(model_results[available], use_container_width=True)
