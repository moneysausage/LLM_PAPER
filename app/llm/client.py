import json
import uuid

from openai import OpenAI

from app.config import settings
from app.document.model import DocumentModel
from app.llm.prompts import LLMSuggestion, build_enhance_prompt
from app.rules.base import Issue


SYSTEM_PROMPT = """你是毕业论文格式审查助手。根据规则引擎检出的问题和文档上下文，给出清晰、可操作的修改建议。
必须以 JSON 数组格式回复，每个元素包含：
- issue_id: 关联的问题 ID（字符串，可为 null）
- position_index: 建议修改的段落索引（整数，可为 null）
- explanation: 向学生解释问题原因（中文）
- suggested_change: 具体建议修改内容（中文）
- confidence: 0 到 1 之间的小数
- modification_type: "text" 或 "style"
不要输出 JSON 以外的任何内容。"""


class LLMClient:
    def enhance(self, doc: DocumentModel, issues: list[Issue]) -> list[LLMSuggestion]:
        if not issues:
            return []

        if not settings.llm_enabled:
            return self._fallback_suggestions(issues)

        client = OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_api_base)
        user_prompt = build_enhance_prompt(doc, issues)

        response = client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        content = response.choices[0].message.content or "{}"
        return self._parse_response(content, issues)

    def _parse_response(self, content: str, issues: list[Issue]) -> list[LLMSuggestion]:
        try:
            payload = json.loads(content)
        except json.JSONDecodeError:
            return self._fallback_suggestions(issues)

        raw_items = payload if isinstance(payload, list) else payload.get("suggestions", [])
        suggestions: list[LLMSuggestion] = []
        for index, item in enumerate(raw_items):
            suggestions.append(
                LLMSuggestion(
                    id=f"sug_{index + 1:03d}",
                    issue_id=item.get("issue_id"),
                    position_index=item.get("position_index"),
                    explanation=item.get("explanation", ""),
                    suggested_change=item.get("suggested_change", ""),
                    confidence=float(item.get("confidence", 0.5)),
                    modification_type=item.get("modification_type", "text"),
                )
            )
        return suggestions or self._fallback_suggestions(issues)

    def _fallback_suggestions(self, issues: list[Issue]) -> list[LLMSuggestion]:
        suggestions: list[LLMSuggestion] = []
        for index, issue in enumerate(issues, start=1):
            suggestions.append(
                LLMSuggestion(
                    id=f"sug_{index:03d}",
                    issue_id=issue.id,
                    position_index=issue.position_index,
                    explanation=f"规则「{issue.rule_name}」检测到：{issue.message}",
                    suggested_change=issue.suggested_fix or "请根据学校格式规范手动修改。",
                    confidence=0.6,
                    modification_type="text",
                )
            )
        return suggestions
