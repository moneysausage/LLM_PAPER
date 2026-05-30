from pathlib import Path

from app.document.parser import DocxParser
from app.llm.client import LLMClient
from app.rules.registry import RuleRegistry
from app.storage.repository import ReviewRecord, ReviewRepository, ReviewStatus


class ReviewPipeline:
    def __init__(
        self,
        parser: DocxParser | None = None,
        rules: RuleRegistry | None = None,
        llm: LLMClient | None = None,
        repository: ReviewRepository | None = None,
    ):
        self.parser = parser or DocxParser()
        self.rules = rules or RuleRegistry()
        self.llm = llm or LLMClient()
        self.repository = repository or ReviewRepository()

    def run(self, record: ReviewRecord) -> ReviewRecord:
        try:
            doc = self.parser.parse(Path(record.upload_path))
            issues = self.rules.run_all(doc)
            suggestions = self.llm.enhance(doc, issues)
            record.issues = issues
            record.suggestions = suggestions
            record.status = ReviewStatus.COMPLETED
            record.error = None
        except Exception as exc:  # noqa: BLE001 - surface pipeline errors to UI
            record.status = ReviewStatus.FAILED
            record.error = str(exc)
        return self.repository.save(record)
