"""Shared pagination and response schemas."""

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class StrictSchema(BaseModel):
    """Base schema rejecting unknown fields."""

    model_config = ConfigDict(extra="forbid", from_attributes=True)


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated list response."""

    items: list[T]
    total: int
    limit: int
    offset: int
