from app.rules.base import Issue, Rule
from app.rules.placeholders import EmptyParagraphStubRule, HeadingExistsStubRule


class RuleRegistry:
    def __init__(self, rules: list[Rule] | None = None):
        self._rules = rules or [HeadingExistsStubRule(), EmptyParagraphStubRule()]

    def run_all(self, doc) -> list[Issue]:
        issues: list[Issue] = []
        for rule in self._rules:
            issues.extend(rule.check(doc))
        return issues
