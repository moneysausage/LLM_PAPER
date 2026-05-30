import tempfile
import unittest
from pathlib import Path

from docx import Document

from app.document.parser import DocxParser
from app.rules.registry import RuleRegistry


class DocxParserTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.docx_path = Path(self.temp_dir.name) / "sample.docx"
        document = Document()
        document.add_paragraph("毕业论文标题", style="Heading 1")
        document.add_paragraph("这是正文第一段。")
        document.add_paragraph("摘要：本文研究了……")
        document.save(str(self.docx_path))
        self.parser = DocxParser()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_parse_sections(self) -> None:
        model = self.parser.parse(self.docx_path)
        self.assertEqual(model.metadata.section_count, 3)
        self.assertEqual(model.sections[0].type.value, "heading")
        self.assertEqual(model.sections[0].level, 1)

    def test_rule_registry_finds_missing_keywords(self) -> None:
        model = self.parser.parse(self.docx_path)
        issues = RuleRegistry().run_all(model)
        rule_ids = {issue.rule_id for issue in issues}
        self.assertIn("abstract_keyword_stub", rule_ids)


if __name__ == "__main__":
    unittest.main()
