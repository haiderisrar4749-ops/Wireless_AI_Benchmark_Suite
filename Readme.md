# Wireless AI Benchmark Suite 

## Prerequisites

- Python 3.10+
- API keys for at least one provider (OpenAI, Anthropic, Google, or HuggingFace)

## Step 1: Install Dependencies

```bash
cd project_directory/

# Install the project and all dependencies (including dev/test deps)
pip install -e ".[dev]"
```

## Step 2: Configure API Keys

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your API keys (at least one is required)
nano .env
```

Set whichever keys you have:
```
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AI...
HUGGINGFACE_API_TOKEN=hf_...
```

## Step 3: Generate Parameterized Tasks

This creates additional benchmark tasks from the Python templates in `data/templates/`:

```bash
python3 scripts/generate_datasets.py
```

You should see output like:
```
Generated 8 tasks from link_budget_template.py
Generated 12 tasks from modulation_template.py
Generated 9 tasks from rf_propagation_template.py
Generated 29 tasks from templates
```

The generated task JSON files are saved to `data/tasks/generated/`.

## Step 4: Run the Evaluation

Run the benchmark against all configured models:

```bash
# Run all tasks against all models with configured API keys
python3 scripts/run_evaluation.py

# Or filter by category
python3 scripts/run_evaluation.py --category rf_propagation

# Or limit the number of tasks
python3 scripts/run_evaluation.py --max-tasks 5
```

Results are saved as JSON to `data/results/report_<run_id>.json`.

## Step 5: Launch the Dashboard

```bash
python3 scripts/launch_dashboard.py
```

This starts a Streamlit server (default: http://localhost:8501). The dashboard has 4 pages:

1. **Leaderboard** — Ranked model comparison with bar charts and radar chart
2. **Task Explorer** — Browse all tasks, view prompts, expected answers, and model responses
3. **Model Detail** — Deep-dive into a single model's performance by category and difficulty
4. **Run Benchmark** — Trigger an evaluation run directly from the UI

## Step 6: Run Tests

```bash
python3 -m pytest tests/ -v
```

All 44 tests should pass. Tests cover:
- Dataset loading and validation
- All grader types (math, text, code, composite)
- Sandbox security (timeout, environment isolation)
- Model adapter registry
- Pipeline result serialization and leaderboard aggregation

## Project Structure Quick Reference

```
src/config/         — Settings and JSON schema validation
src/datasets/       — Task data model, loader, generator, registry
src/models/         — Model adapters (OpenAI, Anthropic, Google, HuggingFace)
src/graders/        — Math, code (sandboxed), text, and composite graders
src/pipeline/       — Async evaluation runner, results, aggregator
src/dashboard/      — Streamlit app with 4 pages
src/utils/          — Logging, async helpers, math utilities
data/schemas/       — JSON schema for task validation
data/tasks/         — Hand-crafted benchmark tasks (20 tasks, 4 categories)
data/templates/     — Python templates for generating task variants
data/results/       — Evaluation output (auto-created, gitignored)
scripts/            — CLI entry points
tests/              — pytest test suite
```

## Troubleshooting

- **"No API keys configured"** — Make sure you created `.env` from `.env.example` and set at least one API key.
- **Import errors** — Run `pip install -e ".[dev]"` from the project root.
- **Sandbox timeout tests slow** — The timeout test waits ~2 seconds by design; this is normal.
- **Dashboard shows no data** — Run an evaluation first (`scripts/run_evaluation.py`) to generate report data.
