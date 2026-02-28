"""Leaderboard page — ranked table, bar charts, radar chart."""

from __future__ import annotations

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from src.pipeline.aggregator import load_all_reports, build_leaderboard, get_task_results_df


def render() -> None:
    st.header("Leaderboard")

    reports = load_all_reports()
    if not reports:
        st.info("No evaluation reports found. Run a benchmark first.")
        return

    df = build_leaderboard(reports)
    if df.empty:
        st.warning("No model results to display.")
        return

    # Ranked table
    st.subheader("Model Rankings")
    display_cols = ["model", "avg_score", "pass_rate", "passed", "total_tasks", "avg_latency"]
    available = [c for c in display_cols if c in df.columns]
    st.dataframe(
        df[available].style.format({
            "avg_score": "{:.3f}",
            "pass_rate": "{:.1%}",
            "avg_latency": "{:.2f}s",
        }),
        use_container_width=True,
    )

    # Bar chart — average score
    st.subheader("Average Score by Model")
    fig_bar = px.bar(df, x="model", y="avg_score", color="model", text_auto=".3f")
    fig_bar.update_layout(yaxis_range=[0, 1], showlegend=False)
    st.plotly_chart(fig_bar, use_container_width=True)

    # Category breakdown radar chart
    cat_cols = [c for c in df.columns if c.startswith("cat_")]
    if cat_cols:
        st.subheader("Performance by Category")
        fig_radar = go.Figure()
        categories = [c.replace("cat_", "") for c in cat_cols]
        for _, row in df.iterrows():
            values = [row.get(c, 0) for c in cat_cols]
            values.append(values[0])  # close the polygon
            fig_radar.add_trace(go.Scatterpolar(
                r=values,
                theta=categories + [categories[0]],
                name=row["model"],
                fill="toself",
            ))
        fig_radar.update_layout(polar=dict(radialaxis=dict(range=[0, 1])))
        st.plotly_chart(fig_radar, use_container_width=True)

    # Pass rate bar chart
    st.subheader("Pass Rate by Model")
    fig_pass = px.bar(df, x="model", y="pass_rate", color="model", text_auto=".1%")
    fig_pass.update_layout(yaxis_range=[0, 1], yaxis_tickformat=".0%", showlegend=False)
    st.plotly_chart(fig_pass, use_container_width=True)
