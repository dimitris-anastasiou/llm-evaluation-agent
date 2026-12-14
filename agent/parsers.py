"""Define validated response schemas for the city example and custom tasks."""

from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, create_model

__all__ = ['CityRecommendation', 'EvaluationScore', 'Feedback', 'PerformanceEvaluation', 'ProductRecommendation',
           'create_model']

type Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class CityRecommendation(BaseModel):
    """City names returned in recommendation order."""

    cities: list[Name] = Field(min_length=1)


class EvaluationScore(BaseModel):
    """Overall recommendation fit on a zero to ten scale."""

    score: float = Field(ge=0, le=10, strict=True)


class ProductRecommendation(BaseModel):
    """Product names for a custom recommendation prompt."""

    products: list[str]


class PerformanceEvaluation(BaseModel):
    """A numeric rating and an explanation."""

    score: float
    remarks: str


class Feedback(BaseModel):
    """User feedback for a custom evaluation prompt."""

    user_id: str
    comments: str
    rating: int
