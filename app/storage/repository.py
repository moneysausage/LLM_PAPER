import json
from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field

from app.config import settings
from app.llm.prompts import LLMSuggestion
from app.rules.base import Issue


class ReviewStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class ReviewRecord(BaseModel):
    id: str
    filename: str
    upload_path: str
    status: ReviewStatus = ReviewStatus.PENDING
    error: str | None = None
    issues: list[Issue] = Field(default_factory=list)
    suggestions: list[LLMSuggestion] = Field(default_factory=list)
    decisions: dict[str, str] = Field(default_factory=dict)
    output_path: str | None = None


class ReviewRepository:
    def __init__(self, meta_dir: Path | None = None):
        self.meta_dir = meta_dir or settings.meta_dir

    def ensure_dirs(self) -> None:
        settings.uploads_dir.mkdir(parents=True, exist_ok=True)
        settings.outputs_dir.mkdir(parents=True, exist_ok=True)
        self.meta_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, review_id: str) -> Path:
        return self.meta_dir / f"{review_id}.json"

    def save(self, record: ReviewRecord) -> ReviewRecord:
        self.ensure_dirs()
        self._path(record.id).write_text(
            record.model_dump_json(indent=2),
            encoding="utf-8",
        )
        return record

    def get(self, review_id: str) -> ReviewRecord | None:
        path = self._path(review_id)
        if not path.exists():
            return None
        return ReviewRecord.model_validate(json.loads(path.read_text(encoding="utf-8")))

    def update_decision(self, review_id: str, suggestion_id: str, decision: str) -> ReviewRecord:
        record = self.get(review_id)
        if record is None:
            raise FileNotFoundError(f"Review {review_id} not found")
        record.decisions[suggestion_id] = decision
        return self.save(record)

    def set_output_path(self, review_id: str, output_path: str) -> ReviewRecord:
        record = self.get(review_id)
        if record is None:
            raise FileNotFoundError(f"Review {review_id} not found")
        record.output_path = output_path
        return self.save(record)
