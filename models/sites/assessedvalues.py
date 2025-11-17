import re
from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field, computed_field, field_validator


class ParcelInfo(BaseModel):
    """Parcel information group"""

    location: str = Field(..., description="Full address location")
    parcel_id: str = Field(
        ..., alias="parcelId", description="Combined Map-Parcel ID"
    )
    book: Optional[str] = None
    page: Optional[str] = None
    property_class: Optional[str] = Field(
        None, alias="class", description="Property classification"
    )
    files: Optional[str] = Field(None, description="PDF link to property card")

    class Config:
        populate_by_name = True
        json_encoders = {datetime: lambda v: v.isoformat()}


class OwnerInfo(BaseModel):
    """Owner information group"""

    owners: List[str] = Field(..., description="List of owner names")
    # full_address: str = Field(..., alias="fullAddress")
    street: Optional[str] = None
    city: Optional[str] = Field(default="BRIDGEWATER")
    state: Optional[str] = Field(default="MA")
    zip_code: Optional[str] = Field(default="02324", alias="zip")

    class Config:
        populate_by_name = True

    
    @computed_field(alias="fullAddress")
    @property
    def full_address(self) -> str:
        """Generate full address from street, city, state, and zip"""
        parts = []
        if self.street:
            parts.append(self.street)
        
        # Build "City, State Zip" part
        location = ", ".join(filter(None, [self.city, self.state]))
        if self.zip_code:
            if location:
                location += f" {self.zip_code}"
            else:
                location = self.zip_code
        
        if location:
            parts.append(location)
        
        return " ".join(parts).strip() or "Address not available"

class CurrentValue(BaseModel):
    """Current assessed value information"""

    year: int = Field(default_factory=lambda: datetime.now().year)
    total: Optional[float] = None

    @field_validator("total", mode="before")
    @classmethod
    def clean_value(cls, v: Any) -> Optional[float]:
        if not v:
            return None
        if isinstance(v, str):
            # Remove $, commas, whitespace
            cleaned = v.replace("$", "").replace(",", "").strip()
            try:
                return float(cleaned) if cleaned else None
            except ValueError:
                return None
        return float(v) if v else None


class AssessedValuesExport(BaseModel):
    """Final export structure for assessed values site"""

    parcel_info: ParcelInfo = Field(..., alias="parcelInfo")
    owner_info: OwnerInfo = Field(..., alias="ownerInfo")
    current_value: CurrentValue = Field(..., alias="currentValue")

    class Config:
        populate_by_name = True

    @classmethod
    def from_raw(
        cls, raw_data: dict, source_url: str
    ) -> "AssessedValuesExport":
        """Factory method to transform flat source data into nested structure"""

        # Build parcelId: Map + Parcel + Ext (if exists)
        parcel_id = f"{raw_data.get('Map', '')}-{raw_data.get('Parcel', '')}"
        # if raw_data.get("Ext"):
        #     parcel_id += f"-{raw_data['Ext']}"

        # Build location: StNo + StNo2 + Street
        location_parts = [
            raw_data.get("StNo", ""),
            raw_data.get("StNo2", ""),
            raw_data.get("Street", ""),
        ]
        location = " ".join(filter(None, location_parts)).strip()

        # Build full address (same as location for this source)
        full_address = location

        # Parse owners: split by common delimiters
        owner_raw = raw_data.get("Owner", "")
        owners = re.split(r"\s*&\s*|,\s*| and ", owner_raw, flags=re.IGNORECASE)
        owners = [o.strip() for o in owners if o.strip()]

        return cls(
            parcelInfo=ParcelInfo(
                location=location,
                parcelId=parcel_id,
                book=raw_data.get("Book"),
                page=raw_data.get("Page"),
                class_=raw_data.get(
                    "Class"
                ),  # Use alias to avoid 'class' keyword
                files=raw_data.get("Card_PDF"),
            ),
            ownerInfo=OwnerInfo(
                owners=owners,
                street=raw_data.get("Street"),
                # city=None,  # Not available in source
                # state=None,  # Not available in source
                # zip=None,  # Not available in source
            ),
            currentValue=CurrentValue(total=raw_data.get("AssdVal")),
        )
