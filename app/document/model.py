from enum import Enum

from pydantic import BaseModel, Field


class SectionType(str, Enum):
    HEADING = "heading"
    PARAGRAPH = "paragraph"
    TABLE = "table"


class Section(BaseModel):
    id: str
    type: SectionType
    level: int | None = None
    text: str
    style_name: str | None = None
    position_index: int


class DocumentMetadata(BaseModel):
    title: str | None = None
    author: str | None = None
    section_count: int = 0


class DocumentModel(BaseModel):
    metadata: DocumentMetadata
    sections: list[Section] = Field(default_factory=list)

    def get_section(self, position_index: int) -> Section | None:
        for section in self.sections:
            if section.position_index == position_index:
                return section
        return None

    def context_around(self, position_index: int, window: int = 1) -> list[Section]:
        indices = {position_index + offset for offset in range(-window, window + 1)}
        return [s for s in self.sections if s.position_index in indices]
