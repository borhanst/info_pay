from pydantic import BaseModel, Field, field_validator, computed_field
from typing import List, Optional, Any
from datetime import datetime
import re

class ParcelInfo(BaseModel):
    location: str = Field(..., description="Site Address")
    parcel_id: str = Field(..., alias="parcelId")

class OwnerInfo(BaseModel):
    owners: List[str] = Field(..., description="List of owner names")
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = Field(None, alias="zip")
    county: Optional[str] = None
    
    @computed_field(alias="fullAddress")
    @property
    def full_address(self) -> str:
        parts = []
        if self.street:
            parts.append(self.street)
        
        location_parts = filter(None, [self.city, self.state])
        location = ", ".join(location_parts)
        if self.zip_code:
            if location:
                location += f" {self.zip_code}"
            else:
                location = self.zip_code
        
        if location:
            parts.append(location)
        
        return " ".join(parts).strip()

class SalesInfo(BaseModel):
    buyer_name: str = Field(..., alias="buyerName")
    book: Optional[str] = None
    page: Optional[str] = None

class CurrentValue(BaseModel):
    building: Optional[float] = None
    land: Optional[float] = None
    land_area_sqm: Optional[float] = Field(None, alias="landAreaSqm")
    
    @field_validator("building", "land", mode="before")
    @classmethod
    def clean_currency(cls, v: Any) -> Optional[float]:
        if not v:
            return None
        if isinstance(v, str):
            cleaned = v.replace("$", "").replace(",", "").strip()
            try:
                return float(cleaned) if cleaned else None
            except ValueError:
                return None
        return float(v) if v else None

class ArcgisPropertyExport(BaseModel):
    parcel_info: ParcelInfo = Field(..., alias="parcelInfo")
    owner_info: OwnerInfo = Field(..., alias="ownerInfo")
    sales_info: Optional[SalesInfo] = Field(None, alias="salesInfo")
    current_value: CurrentValue = Field(..., alias="currentValue")
    files: Optional[str] = Field(None, description="Property Card PDF link")
    
    class Config:
        populate_by_name = True
    
    @classmethod
    def from_raw(cls, raw_data: dict, source_url: str) -> "ArcgisPropertyExport":
        """
        Transform ArcGIS API response data into nested Pydantic model
        
        Expected raw_data keys:
        - SiteAddress, ParcelID, OwnerName, Street, City, State, Zip, County
        - SaleBook, SalePage
        - BuildingValue, LandValue, LandAreaSqM
        - PropertyCardLink
        """
        # Parse owners
        owner_raw = raw_data.get("OwnerName", "")
        owners = re.split(r'\s*&\s*|,\s*| and ', owner_raw, flags=re.IGNORECASE)
        owners = [o.strip() for o in owners if o.strip()]
        
        return cls(
            parcelInfo=ParcelInfo(
                location=raw_data.get("SiteAddress", ""),
                parcelId=raw_data.get("ParcelID", "")
            ),
            ownerInfo=OwnerInfo(
                owners=owners,
                street=raw_data.get("Street"),
                city=raw_data.get("City"),
                state=raw_data.get("State"),
                zip=raw_data.get("Zip"),
                county=raw_data.get("County")
            ),
            salesInfo=SalesInfo(
                buyerName=raw_data.get("BuyerName", raw_data.get("OwnerName", "")),
                book=raw_data.get("SaleBook"),
                page=raw_data.get("SalePage")
            ) if raw_data.get("SaleBook") else None,
            currentValue=CurrentValue(
                building=raw_data.get("BuildingValue"),
                land=raw_data.get("LandValue"),
                landAreaSqM=raw_data.get("LandAreaSqM")
            ),
            files=raw_data.get("PropertyCardLink")
        )