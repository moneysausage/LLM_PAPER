from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

from app.document.parser import _iter_block_items


class TextModification:
    def __init__(self, position_index: int, new_text: str):
        self.position_index = position_index
        self.new_text = new_text


class StyleModification:
    def __init__(self, position_index: int, style_name: str):
        self.position_index = position_index
        self.style_name = style_name


class DocxWriter:
    def apply_modifications(
        self,
        source_path: Path,
        output_path: Path,
        text_mods: list[TextModification] | None = None,
        style_mods: list[StyleModification] | None = None,
    ) -> Path:
        document = Document(str(source_path))
        text_map = {m.position_index: m.new_text for m in (text_mods or [])}
        style_map = {m.position_index: m.style_name for m in (style_mods or [])}

        position_index = 0
        for block in _iter_block_items(document):
            if isinstance(block, Paragraph):
                text = block.text.strip()
                if not text:
                    continue
                if position_index in text_map:
                    block.text = text_map[position_index]
                if position_index in style_map:
                    try:
                        block.style = document.styles[style_map[position_index]]
                    except KeyError:
                        pass
                position_index += 1
            elif isinstance(block, Table):
                rows_text = [
                    " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    for row in block.rows
                ]
                if any(rows_text):
                    if position_index in text_map:
                        first_row = block.rows[0].cells[0]
                        first_row.text = text_map[position_index]
                    position_index += 1

        output_path.parent.mkdir(parents=True, exist_ok=True)
        document.save(str(output_path))
        return output_path
