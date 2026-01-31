"""
SpecSense AI - Pydantic models for product catalog and query parsing.
"""
from typing import Optional

from pydantic import BaseModel, Field


class Product(BaseModel):
    """Structured product from catalog."""

    id: str
    name: str
    category: str
    description: str = ""
    price: float = 0.0
    specs: dict = Field(default_factory=dict)  # e.g. {"weight_kg": 1.2, "battery_hrs": 8}


class UserQueryConstraints(BaseModel):
    """Extracted constraints from a free-form user query."""

    # Hard (structured) constraints
    budget_max: Optional[float] = None
    budget_min: Optional[float] = None
    category: Optional[str] = None
    weight_max_kg: Optional[float] = None
    purpose_keywords: list[str] = Field(default_factory=list)

    # Soft preferences (natural language)
    soft_preferences: list[str] = Field(default_factory=list)


class MatchExplanation(BaseModel):
    """Explainability: why a product was recommended."""

    hard_matches: list[str] = Field(default_factory=list)
    soft_matches: list[str] = Field(default_factory=list)
    trade_offs: list[str] = Field(default_factory=list)
    unmet_needs: list[str] = Field(default_factory=list)


class ProductRecommendation(BaseModel):
    """A single product recommendation with full explainability."""

    product: Product
    explanation: MatchExplanation
    relevance_score: float = 0.0  # 0–1
