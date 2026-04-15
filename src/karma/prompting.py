from __future__ import annotations

from .config import RepoPaths
from .io import read_json, read_text


PROMPT_SPECS = {
    'skills': {'folder': 'prompts', 'filename': 'skills.txt', 'role': 'user'},
    'actions': {'folder': 'resources', 'filename': 'actions.py', 'role': 'user'},
    'role': {'folder': 'prompts', 'filename': 'role.txt', 'role': 'system'},
    'examples': {'folder': 'prompts', 'filename': 'examples.txt', 'role': 'user'},
    'emphasize': {'folder': 'prompts', 'filename': 'emphasize.txt', 'role': 'user'},
    'instruction': {'folder': 'prompts', 'filename': 'instruction.txt', 'role': 'user'},
    'short_term': {'folder': 'prompts', 'filename': 'short_term_memory.txt', 'role': 'user'},
    'long_term': {'folder': 'prompts', 'filename': 'long_term_memory.txt', 'role': 'user'},
}

BASE_PROMPT_ORDER = ['skills', 'actions', 'role', 'examples', 'emphasize', 'long_term', 'instruction']
SHORT_TERM_INSERT_INDEX = 5


def build_prompt_order(include_short_term: bool) -> list[str]:
    prompt_order = list(BASE_PROMPT_ORDER)
    if include_short_term:
        prompt_order.insert(SHORT_TERM_INSERT_INDEX, 'short_term')
    return prompt_order


def load_prompt_bundle(paths: RepoPaths, include_short_term: bool) -> list[dict[str, str]]:
    prompt_order = build_prompt_order(include_short_term)
    messages: list[dict[str, str]] = []
    for prompt_name in prompt_order:
        spec = PROMPT_SPECS[prompt_name]
        prompt_path = getattr(paths, f"{spec['folder']}_dir") / spec['filename']
        messages.append({'role': spec['role'], 'content': read_text(prompt_path)})
    return messages


def describe_prompt_sources(paths: RepoPaths, include_short_term: bool) -> list[dict[str, str | bool]]:
    manifest: list[dict[str, str | bool]] = []
    for prompt_name in build_prompt_order(include_short_term):
        spec = PROMPT_SPECS[prompt_name]
        prompt_path = getattr(paths, f"{spec['folder']}_dir") / spec['filename']
        manifest.append(
            {
                'name': prompt_name,
                'role': spec['role'],
                'path': str(prompt_path.relative_to(paths.root)),
                'included': True,
            }
        )
    return manifest


def load_short_term_flag(paths: RepoPaths) -> bool:
    payload = read_json(paths.logs_dir / 'similarity_flag.json', default={}) or {}
    return bool(payload.get('similarity_flag', False))


def load_task_description(paths: RepoPaths) -> str:
    payload = read_json(paths.logs_dir / 'task_description.json', default={}) or {}
    return str(payload.get('task_description', '')).strip()
