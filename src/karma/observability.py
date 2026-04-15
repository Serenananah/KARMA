from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .config import RepoPaths
from .io import write_json, write_text


@dataclass
class RunArtifacts:
    artifacts_root: Path
    run_dir: Path
    run_id: str
    created_at_utc: str

    def save_messages(self, messages: list[dict]) -> None:
        write_json(self.run_dir / 'messages.json', messages)

    def save_response(self, response_payload: dict) -> None:
        write_json(self.run_dir / 'response.json', response_payload)

    def save_generated_code(self, code: str) -> None:
        write_text(self.run_dir / 'generated_code.py', code)

    def save_metadata(self, metadata: dict) -> None:
        write_json(self.run_dir / 'metadata.json', metadata)

    def save_summary(self, summary: dict) -> None:
        write_json(self.run_dir / 'summary.json', summary)

    def update_latest_pointer(self) -> None:
        write_json(
            self.artifacts_root / 'latest_run.json',
            {
                'run_id': self.run_id,
                'run_dir': str(self.run_dir),
                'created_at_utc': self.created_at_utc,
            },
        )


def create_run_artifacts(paths: RepoPaths) -> RunArtifacts:
    created_at = datetime.now(timezone.utc)
    run_id = created_at.strftime('%Y%m%d-%H%M%S')
    run_dir = paths.artifacts_dir / 'runs' / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    artifacts = RunArtifacts(
        artifacts_root=paths.artifacts_dir,
        run_dir=run_dir,
        run_id=run_id,
        created_at_utc=created_at.isoformat(),
    )
    artifacts.update_latest_pointer()
    return artifacts
