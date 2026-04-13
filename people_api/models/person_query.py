"""MODELS - PERSON - QUERY
Person Query parameters model for filtering and pagination
"""

# # Native # #
from typing import Optional

# # Installed # #
from pydantic import BaseModel, Field, validator


class PersonQuery(BaseModel):
    """Query parameters for filtering and paginating people"""
    page: Optional[int] = Field(
        default=1,
        description="Page number for pagination",
        ge=1
    )
    per_page: Optional[int] = Field(
        default=20,
        description="Number of items per page",
        ge=1,
        le=100
    )
    name: Optional[str] = Field(
        default=None,
        description="Name to filter by (case-insensitive partial match)"
    )
    min_age: Optional[int] = Field(
        default=None,
        description="Minimum age to filter by",
        ge=0
    )
    max_age: Optional[int] = Field(
        default=None,
        description="Maximum age to filter by",
        ge=0
    )

    @validator('max_age')
    def check_age_range(cls, v, values):
        """Validate that max_age is not less than min_age"""
        min_age = values.get('min_age')
        if min_age is not None and v is not None and v < min_age:
            raise ValueError('max_age must be greater than or equal to min_age')
        return v

    class Config:
        extra = 'forbid'
