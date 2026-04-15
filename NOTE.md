# NOTE

## Repository Issues Observed In The Official Release

1. Secrets are expected to be edited directly inside Python files (`scripts/llm_as_planner.py`, `scripts/execute_LLM_plan.py`), which is unsafe and makes experiments non-reproducible.
2. Absolute paths such as `/home/user/wzx/karma/...` are hard-coded throughout the repository, which breaks portability across machines and servers.
3. Planning logic, prompt construction, file I/O, and artifact persistence are mixed together in a single script, which makes debugging and ablation difficult.
4. Runtime outputs are written back into source-adjacent folders without a run boundary, so it is hard to trace which prompt set produced which generated function.
5. The default branch and the code branch are inconsistent: the default branch is almost empty, while the implementation currently lives on `master`.
6. Entry scripts previously referenced a different repository name (`SMART-LLM1`) instead of the current repo, which can silently break execution.

## Refactor Decisions In This Branch

1. Introduced an installable `src/karma` package for the planner-side workflow.
2. Replaced inline secret editing with environment-variable based configuration.
3. Added a dedicated artifact directory (`artifacts/runs/...`) for observability and reproducibility.
4. Rewrote the main planner and pipeline entrypoints to use repository-relative paths.
5. Kept the legacy executor in place for compatibility, while isolating new planner utilities in a cleaner structure.

## Remaining Work

1. Fully modularize `scripts/execute_LLM_plan.py` and the simulator control stack.
2. Move memory update logic into package modules with tests.
3. Add integration tests around prompt assembly and generated-function extraction.
