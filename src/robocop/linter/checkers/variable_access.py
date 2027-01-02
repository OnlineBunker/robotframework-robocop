"""Checker for rules reported on how variables are accessed."""

from __future__ import annotations

from typing import TYPE_CHECKING

from robot.api import Token

from robocop.linter.rules import VisitorChecker, variables
from robocop.linter.utils.misc import normalize_robot_name
from robocop.parsing.variables import VariableMatches  # type: ignore[attr-defined]

if TYPE_CHECKING:
    from robot.parsing.model.statements import Node, Statement
    from robot.variables.search import VariableMatch


class VariableAccessChecker(VisitorChecker):
    """Checker for rules reported on the syntax used to access variables."""

    inconsistent_variable_access: variables.InconsistentVariableAccessRule

    EXTENDED = "extended"
    ITEM = "item"

    def __init__(self) -> None:
        self.first_access: dict[str, str] = {}
        self.reported: set[str] = set()
        super().__init__()

    def visit_File(self, node: Node) -> None:  # noqa: N802
        self.first_access = {}
        self.reported = set()
        self.generic_visit(node)

    def visit_Statement(self, node: Statement) -> None:  # noqa: N802
        for token in node.data_tokens:
            if token.type in (Token.COMMENT, Token.SEPARATOR, Token.EOL, Token.EOS):
                continue
            if "${" not in token.value:
                continue
            self.check_token(token)

    def check_token(self, token: Token) -> None:
        for variable_match in VariableMatches(token.value, ignore_errors=True):
            if variable_match.identifier != "$":
                continue
            name, access = self.split_access(variable_match)
            if access is None:
                continue
            normalized_name = normalize_robot_name(name)
            if normalized_name in self.reported:
                continue
            first_access = self.first_access.setdefault(normalized_name, access)
            if first_access == access:
                continue
            self.reported.add(normalized_name)
            self.inconsistent_variable_access.report(
                name=f"${{{name}}}",
                lineno=token.lineno,
                col=token.col_offset + variable_match.start + 1,
                end_col=token.col_offset + variable_match.start + len(variable_match.match) + 1,
            )

    @classmethod
    def split_access(cls, variable_match: VariableMatch) -> tuple[str, str | None]:
        """Return the variable name and the access syntax used in the match."""
        base = variable_match.base
        if not base or "${" in base:
            return "", None
        name = base
        extended = False
        for index, char in enumerate(base):
            if char in ".[":
                name = base[:index]
                extended = True
                break
        item_access = bool(variable_match.items)
        if extended and item_access:
            return name, None  # both syntaxes used in a single access, such as ${dict.key}[item]
        if extended:
            return name, cls.EXTENDED
        if item_access:
            return name, cls.ITEM
        return name, None
