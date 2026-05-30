from abc import ABC, abstractmethod
from enum import Enum

from pydantic import BaseModel, Field

from app.document.model import DocumentModel


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class Issue(BaseModel):
    id: str
    rule_id: str
    rule_name: str
    severity: Severity
    position_index: int | None = None
    message: str
    suggested_fix: str | None = None
    auto_fixable: bool = False


class Rule(ABC):
    id: str
    name: str

    @abstractmethod
    def check(self, doc: DocumentModel) -> list[Issue]:
        raise NotImplementedError
