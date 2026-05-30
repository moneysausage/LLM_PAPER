from pydantic import BaseModel, Field

from app.document.model import DocumentModel
from app.rules.base import Issue


class LLMSuggestion(BaseModel):
    id: str
    issue_id: str | None = None
    position_index: int | None = None
    explanation: str
    suggested_change: str
    confidence: float = Field(ge=0.0, le=1.0)
    modification_type: str = "text"  # text | style


def build_enhance_prompt(doc: DocumentModel, issues: list[Issue]) -> str:
    if not issues:
        return "文档未发现格式问题。"

    blocks: list[str] = []
    for issue in issues:
        context_lines = []
        if issue.position_index is not None:
            for section in doc.context_around(issue.position_index, window=1):
                context_lines.append(
                    f"[{section.position_index}] ({section.type.value}) {section.text[:200]}"
                )
        blocks.append(
            "\n".join(
                [
                    f"Issue ID: {issue.id}",
                    f"Rule: {issue.rule_name}",
                    f"Message: {issue.message}",
                    f"Suggested fix: {issue.suggested_fix or '无'}",
                    "Context:",
                    *(context_lines or ["（无具体段落上下文）"]),
                ]
            )
        )
    return "\n\n---\n\n".join(blocks)
