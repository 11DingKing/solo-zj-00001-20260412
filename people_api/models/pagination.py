"""MODELS - PAGINATION
Pagination response model
"""

# # Native # #
from typing import List, Generic, TypeVar

# # Installed # #
from pydantic import BaseModel, Field

# # Package # #
from .person_read import PersonRead

__all__ = ("PaginatedResponse", "PeoplePaginatedResponse")

T = TypeVar('T')


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response model"""
    data: List[T] = Field(..., description="List of items")
    page: int = Field(..., description="Current page number")
    per_page: int = Field(..., description="Number of items per page")
    total: int = Field(..., description="Total number of items")
    total_pages: int = Field(..., description="Total number of pages")


class PeoplePaginatedResponse(PaginatedResponse[PersonRead]):
    """Paginated response for people list"""
    pass
