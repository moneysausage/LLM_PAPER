from pathlib import Path

from app.document.writer import DocxWriter, StyleModification, TextModification
from app.llm.prompts import LLMSuggestion
from app.storage.repository import ReviewRecord, ReviewRepository


class ModificationApplier:
    def __init__(
        self,
        writer: DocxWriter | None = None,
        repository: ReviewRepository | None = None,
    ):
        self.writer = writer or DocxWriter()
        self.repository = repository or ReviewRepository()

    def apply(self, record: ReviewRecord) -> Path:
        accepted = {
            suggestion.id: suggestion
            for suggestion in record.suggestions
            if record.decisions.get(suggestion.id) == "accepted"
        }
        text_mods: list[TextModification] = []
        style_mods: list[StyleModification] = []

        for suggestion in accepted.values():
            if suggestion.position_index is None:
                continue
            if suggestion.modification_type == "style":
                style_mods.append(
                    StyleModification(suggestion.position_index, suggestion.suggested_change)
                )
            else:
                text_mods.append(
                    TextModification(suggestion.position_index, suggestion.suggested_change)
                )

        output_path = Path(record.upload_path).parent.parent / "outputs" / f"{record.id}_revised.docx"
        self.writer.apply_modifications(
            source_path=Path(record.upload_path),
            output_path=output_path,
            text_mods=text_mods,
            style_mods=style_mods,
        )
        self.repository.set_output_path(record.id, str(output_path))
        return output_path
