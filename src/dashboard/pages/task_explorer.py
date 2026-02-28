"""Task Explorer page — browse tasks and model responses."""

from __future__ import annotations

import streamlit as st
import pandas as pd

from src.datasets.registry import load_all_tasks
from src.pipeline.aggregator import load_all_reports, get_task_results_df


def render() -> None:
    st.header("Task Explorer")

    tasks = load_all_tasks(include_generated=False)
    if not tasks:
        st.info("No tasks found.")
        return

    # Filters
    col1, col2, col3 = st.columns(3)
    categories = sorted({t.category.value for t in tasks})
    types = sorted({t.task_type.value for t in tasks})
    difficulties = sorted({t.difficulty.value for t in tasks})

    with col1:
        sel_cat = st.selectbox("Category", ["All"] + categories)
    with col2:
        sel_type = st.selectbox("Task Type", ["All"] + types)
    with col3:
        sel_diff = st.selectbox("Difficulty", ["All"] + difficulties)

    filtered = tasks
    if sel_cat != "All":
        filtered = [t for t in filtered if t.category.value == sel_cat]
    if sel_type != "All":
        filtered = [t for t in filtered if t.task_type.value == sel_type]
    if sel_diff != "All":
        filtered = [t for t in filtered if t.difficulty.value == sel_diff]

    st.write(f"Showing {len(filtered)} tasks")

    # Task list
    for task in filtered:
        with st.expander(f"[{task.difficulty.value.upper()}] {task.task_id} — {task.category.value} / {task.task_type.value}"):
            st.markdown("**Prompt:**")
            st.text(task.prompt)

            if task.expected_answer.numeric_value is not None:
                st.markdown(f"**Expected:** {task.expected_answer.numeric_value} {task.expected_answer.unit or ''}")
            if task.expected_answer.code_output:
                st.markdown(f"**Expected output:** `{task.expected_answer.code_output}`")
            if task.expected_answer.keywords:
                st.markdown(f"**Keywords:** {', '.join(task.expected_answer.keywords)}")

            # Show model responses if available
            reports = load_all_reports()
            if reports:
                results_df = get_task_results_df(reports)
                if not results_df.empty:
                    task_results = results_df[results_df["task_id"] == task.task_id]
                    if not task_results.empty:
                        st.markdown("---")
                        st.markdown("**Model Responses:**")
                        for _, row in task_results.iterrows():
                            status = "✅" if row.get("passed") else "❌"
                            st.markdown(f"{status} **{row['model_name']}** — Score: {row.get('score', 0):.2f}")
                            with st.container():
                                st.text(row.get("response_text", "")[:500])
