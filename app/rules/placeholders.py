from app.document.model import DocumentModel, SectionType
from app.rules.base import Issue, Rule, Severity


class HeadingExistsStubRule(Rule):
    id = "heading_exists_stub"
    name = "一级标题检测（占位）"

    def check(self, doc: DocumentModel) -> list[Issue]:
        headings = [s for s in doc.sections if s.type == SectionType.HEADING and s.level == 1]
        if headings:
            return []
        return [
            Issue(
                id="issue_heading_missing",
                rule_id=self.id,
                rule_name=self.name,
                severity=Severity.ERROR,
                message="文档中未检测到一级标题，请确认论文标题段落使用了「标题1/Heading 1」样式。",
                suggested_fix="将论文标题段落设置为一级标题样式。",
                auto_fixable=False,
            )
        ]


class EmptyParagraphStubRule(Rule):
    id = "abstract_keyword_stub"
    name = "摘要关键词检测（占位）"

    def check(self, doc: DocumentModel) -> list[Issue]:
        joined = "\n".join(section.text for section in doc.sections)
        if "摘要" in joined and "关键词" not in joined:
            for section in doc.sections:
                if "摘要" in section.text:
                    return [
                        Issue(
                            id="issue_keywords_missing",
                            rule_id=self.id,
                            rule_name=self.name,
                            severity=Severity.WARNING,
                            position_index=section.position_index,
                            message="检测到「摘要」但未找到「关键词」段落，请补充关键词。",
                            suggested_fix="在摘要后添加「关键词：xxx；xxx」段落。",
                            auto_fixable=False,
                        )
                    ]
        return []
