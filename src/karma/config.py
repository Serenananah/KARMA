from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RepoPaths:
    root: Path
    prompts_dir: Path
    resources_dir: Path
    logs_dir: Path
    memory_dir: Path
    artifacts_dir: Path

    @classmethod
    def discover(cls) -> "RepoPaths":
        root = Path(__file__).resolve().parents[2]
        return cls(
            root=root,
            prompts_dir=root / "prompts",
            resources_dir=root / "resources",
            logs_dir=root / "logs",
            memory_dir=root / "memory",
            artifacts_dir=root / "artifacts",
        )


@dataclass(frozen=True)
class PlannerConfig:
    api_key: str | None
    model: str
    temperature: float
    max_tokens: int

    @classmethod
    def from_env(cls) -> "PlannerConfig":
        return cls(
            api_key=os.getenv("KARMA_OPENAI_API_KEY"),
            model=os.getenv("KARMA_MODEL", "gpt-4o-mini"),
            temperature=float(os.getenv("KARMA_TEMPERATURE", "0")),
            max_tokens=int(os.getenv("KARMA_MAX_TOKENS", "4096")),
        )
