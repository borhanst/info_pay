from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator


class ExportModel(BaseModel):
    """Base model for all exported records with common metadata"""

    source_url: str = Field(..., description="URL where data was extracted")
    extracted_at: datetime = Field(default_factory=datetime.utcnow)
    site_name: str = Field(..., description="Source site identifier")

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class PropertyRecord(BaseModel):
    """Standardized property record format"""

    property_id: str
    owner_name: str
    address: str
    assessed_value: Optional[float] = None
    map_parcel: Optional[str] = None
    classification: Optional[str] = None
    document_link: Optional[str] = None

    # Pydantic validation
    @field_validator("assessed_value", mode="before")
    @classmethod
    def clean_assessed_value(cls, v: Any) -> Optional[float]:
        if not v:
            return None
        if isinstance(v, str):
            # Remove $, commas, handle negatives
            v = v.replace("$", "").replace(",", "").strip()
            try:
                return float(v) if v else None
            except ValueError:
                return None
        return float(v) if v else None


class ProductRecord(BaseModel):
    """Standardized product record format for e-commerce sites"""

    product_id: str
    title: str
    price: Optional[float] = None
    rating: Optional[float] = None
    product_url: Optional[str] = None

    @field_validator("price", mode="before")
    @classmethod
    def clean_price(cls, v: Any) -> Optional[float]:
        if not v:
            return None
        if isinstance(v, str):
            try:
                return float(v.replace("$", "").replace(",", "").strip())
            except ValueError:
                return None
        return float(v)

    @field_validator("rating", mode="before")
    @classmethod
    def clean_rating(cls, v: Any) -> Optional[float]:
        if not v:
            return None
        if isinstance(v, str):
            # Extract first number from "4.5 out of 5 stars"
            import re

            match = re.search(r"(\d+\.?\d*)", v)
            return float(match.group(1)) if match else None
        return float(v)
