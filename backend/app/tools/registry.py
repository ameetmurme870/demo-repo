"""Typed tool registry with Pydantic validation, RBAC, and risk levels."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.errors import ForbiddenError
from app.deps import CurrentUser

RiskLevel = Literal["low", "medium", "high"]


@dataclass(frozen=True)
class ToolContext:
    """Execution context passed to every tool handler."""

    db: Session
    user: CurrentUser
    untrusted_source: bool = False


@dataclass(frozen=True)
class ToolDef:
    """Registered agent tool definition."""

    name: str
    description: str
    args_schema: type[BaseModel]
    permission_roles: tuple[str, ...]
    risk_level: RiskLevel
    handler: Callable[[ToolContext, Any], dict[str, Any]]
    allow_from_untrusted: bool = True


class ToolRegistry:
    """Central registry of all agent-callable tools."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolDef] = {}

    def register(self, tool: ToolDef) -> None:
        """Register a tool definition."""
        self._tools[tool.name] = tool

    def get(self, name: str) -> ToolDef | None:
        """Look up a tool by name."""
        return self._tools.get(name)

    def gemini_schemas(self, role: str) -> list[dict[str, Any]]:
        """Return JSON tool schemas filtered to what the caller's role may invoke."""
        out: list[dict[str, Any]] = []
        for tool in self._tools.values():
            if role not in tool.permission_roles:
                continue
            schema = tool.args_schema.model_json_schema()
            schema.pop("title", None)
            out.append(
                {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": schema,
                }
            )
        return out

    def validate_and_check(
        self, name: str, raw_args: dict[str, Any], ctx: ToolContext
    ) -> tuple[ToolDef, BaseModel]:
        """Validate tool existence, RBAC, untrusted-input rules, and Pydantic args."""
        tool = self._tools.get(name)
        if not tool:
            raise ValueError(f"Unknown tool: {name}")
        if ctx.user.role not in tool.permission_roles:
            raise ForbiddenError(f"Role '{ctx.user.role}' cannot invoke '{name}'.")
        if ctx.untrusted_source and not tool.allow_from_untrusted:
            raise ForbiddenError(f"Tool '{name}' cannot be triggered from untrusted content.")
        parsed = tool.args_schema.model_validate(raw_args)
        return tool, parsed


registry = ToolRegistry()
