# KARMA Refactor Branch

This branch reorganizes the original `WZX0Swarm0Robotics/KARMA` codebase into a structure that is easier to inspect, configure, and extend for experiments.

## What Changed

- The planner is now an installable package under `src/karma` instead of a hard-coded standalone script.
- Configuration is loaded from environment variables instead of editing API keys directly inside source files.
- Prompt loading, JSON I/O, and run artifact persistence are split into dedicated modules.
- Planner runs now write reproducibility artifacts under `artifacts/runs/<timestamp>/`, together with a compact run summary and a latest-run pointer.
- Legacy execution scripts remain available under `scripts/`, but entrypoints now use repository-relative paths.

## Repository Layout

```text
KARMA/
├── artifacts/              # planner run outputs and metadata
├── logs/                   # legacy runtime logs consumed by the original executor
├── memory/                 # long-term and short-term memory files
├── prompts/                # prompt templates used by the planner
├── resources/              # action definitions and simulator resources
├── scripts/                # thin entrypoints and legacy runtime scripts
├── src/karma/              # refactored planner package
├── ALFRED_L/               # task assets from the original repository
└── NOTE.md                 # repository observations and refactor notes
```

## Installation

```bash
cd KARMA
python3 -m pip install -e .
export KARMA_OPENAI_API_KEY=your_api_key_here
```

## Planner Usage

Dry-run mode materializes prompts and metadata without calling the API:

```bash
python3 scripts/llm_as_planner.py --dry-run
```

Run the planner with an explicit task:

```bash
python3 scripts/llm_as_planner.py --task "wash an apple and put it on the countertop"
```

The run will create:

- `artifacts/runs/<timestamp>/messages.json`
- `artifacts/runs/<timestamp>/metadata.json`
- `artifacts/runs/<timestamp>/response.json` when the API is used
- `artifacts/runs/<timestamp>/generated_code.py` when a function is generated
- `artifacts/runs/<timestamp>/summary.json` for a concise machine-readable run summary
- `artifacts/latest_run.json` to quickly locate the newest planner run

## Notes

- `scripts/execute_LLM_plan.py` is still part of the legacy runtime and has not yet been fully modularized.
- The original data directories are kept intact to avoid breaking the simulator workflow while improving the planner-side organization first.
