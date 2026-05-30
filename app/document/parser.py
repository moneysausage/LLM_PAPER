from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

from app.document.model import DocumentMetadata, DocumentModel, Section, SectionType


def _heading_level(paragraph: Paragraph) -> int | None:
    style_name = (paragraph.style.name or "").lower()
    if "heading" in style_name or "标题" in style_name:
        for level in range(1, 10):
            if str(level) in style_name:
                return level
        return 1
    if paragraph.style.name and paragraph.style.name.startswith("Heading"):
        try:
            return int(paragraph.style.name.replace("Heading ", ""))
        except ValueError:
            return 1
    return None


def _iter_block_items(document: Document):
    body = document.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, document)
        elif child.tag == qn("w:tbl"):
            yield Table(child, document)


class DocxParser:
    def parse(self, file_path: Path) -> DocumentModel:
        document = Document(str(file_path))
        sections: list[Section] = []
        position_index = 0

        for block in _iter_block_items(document):
            if isinstance(block, Paragraph):
                text = block.text.strip()
                if not text:
                    continue
                level = _heading_level(block)
                section_type = SectionType.HEADING if level else SectionType.PARAGRAPH
                sections.append(
                    Section(
                        id=f"sec_{position_index}",
                        type=section_type,
                        level=level,
                        text=text,
                        style_name=block.style.name if block.style else None,
                        position_index=position_index,
                    )
                )
                position_index += 1
            elif isinstance(block, Table):
                rows_text = []
                for row in block.rows:
                    cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if cells:
                        rows_text.append(" | ".join(cells))
                if rows_text:
                    sections.append(
                        Section(
                            id=f"sec_{position_index}",
                            type=SectionType.TABLE,
                            text="\n".join(rows_text),
                            style_name=None,
                            position_index=position_index,
                        )
                    )
                    position_index += 1

        metadata = DocumentMetadata(
            title=sections[0].text if sections else None,
            author=document.core_properties.author,
            section_count=len(sections),
        )
        return DocumentModel(metadata=metadata, sections=sections)
