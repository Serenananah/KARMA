from __future__ import annotations

import argparse
import json
from typing import Any

from openai import OpenAI

from .config import PlannerConfig, RepoPaths
from .io import write_json, write_text
from .observability import create_run_artifacts
from .prompting import describe_prompt_sources, load_prompt_bundle, load_short_term_flag, load_task_description


def extract_python_function(response_text: str) -> str:
    lines = response_text.strip().splitlines()
    captured: list[str] = []
    recording = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('def '):
            recording = True
        if stripped.startswith('```'):
            continue
        if recording:
            captured.append(line)
    return '\n'.join(captured).strip()


def build_messages(paths: RepoPaths, include_short_term: bool, task_description: str | None = None) -> list[dict[str, str]]:
    messages = load_prompt_bundle(paths, include_short_term=include_short_term)
    description = task_description or load_task_description(paths)
    if description:
        messages.append({'role': 'user', 'content': description})
    return messages


def run_planner(task_description: str | None = None, dry_run: bool = False) -> dict[str, Any]:
    paths = RepoPaths.discover()
    config = PlannerConfig.from_env()
    include_short_term = load_short_term_flag(paths)
    resolved_task_description = task_description or load_task_description(paths)
    messages = build_messages(paths, include_short_term=include_short_term, task_description=task_description)
    prompt_sources = describe_prompt_sources(paths, include_short_term=include_short_term)
    artifacts = create_run_artifacts(paths)
    artifacts.save_messages(messages)

    metadata = {
        'run_id': artifacts.run_id,
        'created_at_utc': artifacts.created_at_utc,
        'model': config.model,
        'temperature': config.temperature,
        'max_tokens': config.max_tokens,
        'dry_run': dry_run,
        'task_description': resolved_task_description,
        'include_short_term_memory': include_short_term,
        'prompt_sources': prompt_sources,
    }
    artifacts.save_metadata(metadata)
    write_json(paths.logs_dir / 'messages.json', messages)

    if dry_run:
        summary = {
            'status': 'dry_run',
            'run_id': artifacts.run_id,
            'message_count': len(messages),
            'function_name': None,
            'generated_code_lines': 0,
            'task_description': resolved_task_description,
        }
        artifacts.save_summary(summary)
        return {
            'messages': messages,
            'run_dir': str(artifacts.run_dir),
            'generated_code': '',
            'function_name': None,
            'summary': summary,
        }

    if not config.api_key:
        raise RuntimeError('KARMA_OPENAI_API_KEY is not set. Export it before running the planner.')

    client = OpenAI(api_key=config.api_key)
    response = client.chat.completions.create(
        model=config.model,
        messages=messages,
        max_tokens=config.max_tokens,
        temperature=config.temperature,
    )
    payload = response.model_dump()
    artifacts.save_response(payload)

    response_text = response.choices[0].message.content or ''
    generated_code = extract_python_function(response_text)
    artifacts.save_generated_code(generated_code)

    function_name = None
    for line in generated_code.splitlines():
        stripped = line.strip()
        if stripped.startswith('def '):
            function_name = stripped.split('(', 1)[0].split()[1]
            break

    if generated_code:
        write_text(paths.logs_dir / 'generated_code.py', generated_code + '\n')
    write_json(paths.logs_dir / 'generated_function_name.json', {'function_name': function_name})

    summary = {
        'status': 'completed',
        'run_id': artifacts.run_id,
        'message_count': len(messages),
        'function_name': function_name,
        'generated_code_lines': len(generated_code.splitlines()) if generated_code else 0,
        'task_description': resolved_task_description,
    }
    artifacts.save_summary(summary)

    return {
        'messages': messages,
        'response': payload,
        'generated_code': generated_code,
        'function_name': function_name,
        'run_dir': str(artifacts.run_dir),
        'summary': summary,
    }


def cli_main() -> None:
    parser = argparse.ArgumentParser(description='Run the refactored KARMA planner.')
    parser.add_argument('--task', default=None, help='Optional task description. Falls back to logs/task_description.json.')
    parser.add_argument('--dry-run', action='store_true', help='Only materialize prompt artifacts without calling the API.')
    args = parser.parse_args()

    result = run_planner(task_description=args.task, dry_run=args.dry_run)
    print(
        json.dumps(
            {
                'run_dir': result['run_dir'],
                'function_name': result.get('function_name'),
                'message_count': len(result['messages']),
                'generated_code_lines': len(result.get('generated_code', '').splitlines()) if result.get('generated_code') else 0,
                'status': result['summary']['status'],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == '__main__':
    cli_main()
