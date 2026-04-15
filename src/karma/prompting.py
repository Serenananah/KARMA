from __future__ import annotations

from .config import RepoPaths
from .io import read_json, read_text


PROMPT_FILES = {
    "skills": ("prompts", "skills.txt"),
    "actions": ("resources", "actions.py"),
    "role": ("prompts", "role.txt"),
    "examples": ("prompts", "examples.txt"),
    "emphasize": ("prompts", "emphasize.txt"),
    "instruction": ("prompts", "instruction.txt"),
    "short_term": ("prompts", "short_term_memory.txt"),
    "long_term": ("prompts", "long_term_memory.txt"),
}


def load_prompt_bundle(paths: RepoPaths, include_short_term: bool) -> list[dict[str, str]]:
    prompts = {
        name: read_text(getattr(paths, f"{folder}_dir") / filename)
        for name, (folder, filename) in PROMPT_FILES.items()
    }
    messages = [
        {"role": "user", "content": prompts["skills"]},
        {"role": "user", "content": prompts["actions"]},
        {"role": "system", "content": prompts["role"]},
        {"role": "user", "content": prompts["examples"]},
        {"role": "user", "content": prompts["emphasize"]},
        {"role": "user", "content": prompts["long_term"]},
        {"role": "user", "content": prompts["instruction"]},
    ]
    if include_short_term:
        messages.insert(5, {"role": "user", "content": prompts["short_term"]})
    return messages


def load_short_term_flag(paths: RepoPaths) -> bool:
    payload = read_json(paths.logs_dir / "similarity_flag.json", default={}) or {}
    return bool(payload.get("similarity_flag", False))


def load_task_description(paths: RepoPaths) -> str:
    payload = read_json(paths.logs_dir / "task_description.json", default={}) or {}
    return str(payload.get("task_description", "")).strip()
