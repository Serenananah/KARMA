from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from .config import RepoPaths
from .io import write_json, write_text


@dataclass
class RunArtifacts:
    run_dir: Path

    def save_messages(self, messages: list[dict]) -> None:
        write_json(self.run_dir / "messages.json", messages)

    def save_response(self, response_payload: dict) -> None:
        write_json(self.run_dir / "response.json", response_payload)

    def save_generated_code(self, code: str) -> None:
        write_text(self.run_dir / "generated_code.py", code)

    def save_metadata(self, metadata: dict) -> None:
        write_json(self.run_dir / "metadata.json", metadata)


def create_run_artifacts(paths: RepoPaths) -> RunArtifacts:
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    run_dir = paths.artifacts_dir / "runs" / timestamp
    run_dir.mkdir(parents=True, exist_ok=True)
    return RunArtifacts(run_dir=run_dir)
