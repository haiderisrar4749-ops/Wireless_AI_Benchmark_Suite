"""Run Benchmark page — interactive evaluation trigger."""

from __future__ import annotations

import asyncio
import streamlit as st

from src.config.settings import load_settings
from src.datasets.registry import load_all_tasks
from src.models.base_adapter import ModelConfig
from src.models.registry import create_adapter
from src.pipeline.aggregator import save_report
from src.pipeline.runner import EvaluationRunner


def render() -> None:
    st.header("Run Benchmark")

    settings = load_settings()

    st.subheader("Available API Keys")
    providers = {
        "OpenAI": bool(settings.providers.openai_api_key),
        "Anthropic": bool(settings.providers.anthropic_api_key),
        "Google": bool(settings.providers.google_api_key),
        "HuggingFace": bool(settings.providers.huggingface_api_token),
    }
    for name, available in providers.items():
        st.write(f"{'✅' if available else '❌'} {name}")

    if not any(providers.values()):
        st.error("No API keys configured. Set them in your .env file.")
        return

    # Model selection
    st.subheader("Select Models")
    selected_models: list[ModelConfig] = []

    if providers["OpenAI"]:
        model_id = st.text_input("OpenAI model", value="gpt-4o")
        if st.checkbox("Include OpenAI", value=True):
            selected_models.append(ModelConfig(
                provider="openai", model_id=model_id,
                api_key=settings.providers.openai_api_key,
            ))

    if providers["Anthropic"]:
        model_id = st.text_input("Anthropic model", value="claude-sonnet-4-20250514")
        if st.checkbox("Include Anthropic", value=True):
            selected_models.append(ModelConfig(
                provider="anthropic", model_id=model_id,
                api_key=settings.providers.anthropic_api_key,
            ))

    if providers["Google"]:
        model_id = st.text_input("Google model", value="gemini-2.0-flash")
        if st.checkbox("Include Google", value=True):
            selected_models.append(ModelConfig(
                provider="google", model_id=model_id,
                api_key=settings.providers.google_api_key,
            ))

    if providers["HuggingFace"]:
        model_id = st.text_input("HuggingFace model", value="mistralai/Mistral-7B-Instruct-v0.2")
        if st.checkbox("Include HuggingFace", value=False):
            selected_models.append(ModelConfig(
                provider="huggingface", model_id=model_id,
                api_key=settings.providers.huggingface_api_token,
            ))

    # Task selection
    st.subheader("Tasks")
    category = st.selectbox("Category filter", ["All", "rf_propagation", "link_budget", "modulation", "standards"])
    max_tasks = st.number_input("Max tasks", min_value=1, max_value=100, value=20)
    include_generated = st.checkbox("Include generated tasks", value=False)

    tasks = load_all_tasks(include_generated=include_generated)
    if category != "All":
        tasks = [t for t in tasks if t.category.value == category]
    tasks = tasks[:max_tasks]

    st.write(f"Will evaluate {len(selected_models)} models on {len(tasks)} tasks")

    # Run button
    if st.button("Run Evaluation", type="primary", disabled=not selected_models or not tasks):
        adapters = [create_adapter(cfg) for cfg in selected_models]
        runner = EvaluationRunner(max_concurrent=settings.evaluation.max_concurrent_requests)

        progress = st.progress(0, text="Starting evaluation...")
        with st.spinner("Running evaluation..."):
            report = asyncio.run(runner.run(adapters, tasks))

        progress.progress(100, text="Complete!")
        path = save_report(report)
        st.success(f"Evaluation complete! Report saved to {path}")
        st.balloons()

        # Show quick summary
        for mr in report.model_reports:
            st.write(f"**{mr.model_name}**: {mr.passed_tasks}/{mr.total_tasks} passed, avg score {mr.average_score:.3f}")
