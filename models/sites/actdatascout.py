# import re
# from datetime import datetime
# from typing import Any, List, Optional

# from pydantic import BaseModel, Field, computed_field, field_validator


# class LandDescription(BaseModel):
#     """Land description details"""

#     land_type: Optional[str] = Field(
#         None, alias="landType", description="Type of land"
#     )
#     zoning: Optional[str] = Field(None, description="Zoning classification")
#     code: Optional[str] = Field(None, description="Land code")
#     units: Optional[str] = Field(None, description="Number of units")

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}


# class SalesInfo(BaseModel):
#     """Sales history information"""

#     sale_date: Optional[str] = Field(
#         None, alias="saleDate", description="Date of sale"
#     )
#     book: Optional[str] = Field(None, description="Book number")
#     page: Optional[str] = Field(None, description="Page number")
#     valid_code: Optional[str] = Field(
#         None, alias="validCode", description="Validation code"
#     )
#     sale_price: Optional[str] = Field(
#         None, alias="salePrice", description="Sale price"
#     )
#     buyer_name: Optional[str] = Field(
#         None, alias="buyerName", description="Buyer name"
#     )

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}

#     @field_validator("sale_price", mode="before")
#     @classmethod
#     def clean_price(cls, v: Any) -> Optional[str]:
#         """Clean and convert price string to str"""
#         if not v:
#             return None
#         if isinstance(v, str):
#             cleaned = v.replace("$", "").replace(",", "").strip()
#             try:
#                 return str(cleaned) if cleaned else None
#             except ValueError:
#                 return None
#         return str(v) if v else None


# class Picture(BaseModel):
#     """Property pictures"""

#     picture: Optional[str] = Field(None, description="Picture URL or path")
#     picture_type: Optional[str] = Field(
#         None, alias="pictureType", description="Type of picture"
#     )

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}


# class BuildingAreas(BaseModel):
#     """Building area details"""

#     code: Optional[str] = Field(None, description="Area code")
#     level_description: Optional[str] = Field(
#         None, alias="levelDescription", description="Level description"
#     )
#     description: Optional[str] = Field(None, description="Area description")
#     living_area: Optional[str] = Field(
#         None, alias="livingArea", description="Living area square footage"
#     )
#     gross_area: Optional[str] = Field(
#         None, alias="grossArea", description="Gross area square footage"
#     )

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}


# class ExtraFeatures(BaseModel):
#     """Extra property features"""

#     code: Optional[str] = Field(None, description="Feature code")
#     description: Optional[str] = Field(None, description="Feature description")
#     size: Optional[str] = Field(None, description="Feature size")
#     assessed_value: Optional[str] = Field(
#         None, alias="assessedValue", description="Assessed value of feature"
#     )

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}


# class AssessmentHistory(BaseModel):
#     """Historical assessment values"""

#     fiscal_year: Optional[str] = Field(
#         None, alias="fiscalYear", description="Fiscal year"
#     )
#     land_value: Optional[str] = Field(
#         None, alias="landValue", description="Land value"
#     )
#     total_value: Optional[str] = Field(
#         None, alias="totalValue", description="Total assessed value"
#     )
#     improvements: Optional[str] = Field(
#         None, description="Improvements value"
#     )

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}

#     @field_validator("land_value", "total_value", "improvements", mode="before")
#     @classmethod
#     def clean_value(cls, v: Any) -> Optional[str]:
#         """Clean and convert currency string to str"""
#         if not v:
#             return None
#         if isinstance(v, str):
#             cleaned = v.replace("$", "").replace(",", "").strip()
#             try:
#                 return str(cleaned) if cleaned else None
#             except ValueError:
#                 return None
#         return str(v) if v else None


# class ParcelInfo(BaseModel):
#     """Parcel information group"""

#     type: Optional[str] = Field(None, alias="type", description="Parcel Use")
#     location: str = Field(..., alias="location", description="Physical Address")
#     parcel_id: str = Field(..., alias="parcelId", description="PID (Parcel ID)")
#     map_id: Optional[str] = Field(None, alias="mapId", description="Map ID")
#     block: Optional[str] = Field(None, description="Block number")
#     lot_id: Optional[str] = Field(None, alias="lotId", description="Lot ID")
#     units: Optional[str] = Field(None, description="Number of units")
#     lot_size: Optional[str] = Field(
#         None, alias="lotSize", description="Size in Acres"
#     )

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}


# class OwnerInfo(BaseModel):
#     """Owner information group"""

#     owners: List[str] = Field(..., description="List of owner names")
#     owner_name: Optional[str] = Field(
#         None, alias="ownerName", description="Primary owner name"
#     )
#     street: Optional[str] = Field(None, description="Street address")
#     city: Optional[str] = Field(None, description="City")
#     state: Optional[str] = Field(None, description="State")
#     zip_code: Optional[str] = Field(None, alias="zip", description="ZIP code")

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}

#     @computed_field(alias="fullAddress")
#     @property
#     def full_address(self) -> str:
#         """Generate full address from street, city, state, and zip"""
#         parts = []
#         if self.street:
#             parts.append(self.street)

#         # Build "City, State Zip" part
#         location = ", ".join(filter(None, [self.city, self.state]))
#         if self.zip_code:
#             if location:
#                 location += f" {self.zip_code}"
#             else:
#                 location = self.zip_code

#         if location:
#             parts.append(location)

#         return " ".join(parts).strip() or "Address not available"


# class CurrentValue(BaseModel):
#     """Current assessed value information"""

#     year: str = Field(
#         default_factory=lambda: datetime.now().year,
#         description="Assessment year",
#     )
#     land: Optional[str] = Field(None, description="Land value")
#     total: Optional[str] = Field(None, description="Total assessed value")
#     improvements: Optional[str] = Field(
#         None, description="Improvements value"
#     )

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}

#     @field_validator("land", "total", "improvements", mode="before")
#     @classmethod
#     def clean_value(cls, v: Any) -> Optional[str]:
#         """Clean and convert currency string to str"""
#         if not v:
#             return None
#         if isinstance(v, str):
#             cleaned = v.replace("$", "").replace(",", "").strip()
#             try:
#                 return str(cleaned) if cleaned else None
#             except ValueError:
#                 return None
#         return str(v) if v else None


# class BuildingInfo(BaseModel):
#     """Building information group"""

#     built_year: Optional[str] = Field(
#         None, alias="builtYear", description="Year built"
#     )
#     total_living_area: Optional[str] = Field(
#         None, alias="totalLivingArea", description="Total living area"
#     )
#     style: Optional[str] = Field(None, description="Building style")
#     model: Optional[str] = Field(None, description="Building model")
#     stories: Optional[str] = Field(None, description="Number of stories")
#     foundation: Optional[str] = Field(None, description="Foundation type")
#     roof_material: Optional[str] = Field(
#         None, alias="roofMaterial", description="Roof material"
#     )
#     frame: Optional[str] = Field(None, description="Frame type")
#     primary_ext_walls: Optional[str] = Field(
#         None, alias="primaryExtWalls", description="Primary exterior walls"
#     )
#     primary_str_walls: Optional[str] = Field(
#         None, alias="primarystrWalls", description="Primary strerior walls"
#     )
#     primary_floor_cover: Optional[str] = Field(
#         None, alias="primaryFloorCover", description="Primary floor covering"
#     )
#     ac_type: Optional[str] = Field(
#         None, alias="acType", description="Air conditioning type"
#     )
#     heating_fuel_type: Optional[str] = Field(
#         None, alias="heatingFuelType", description="Heating fuel type"
#     )
#     remodeled_year: Optional[str] = Field(
#         None, alias="remodeledYear", description="Year remodeled"
#     )
#     heating_system: Optional[str] = Field(
#         None, alias="heatingSystem", description="Heating distribution system"
#     )
#     bedrooms: Optional[str] = Field(None, description="Number of bedrooms")
#     occupancy: Optional[str] = Field(
#         None, alias="Occupancy", description="Occupancy status"
#     )
#     grade: Optional[str] = Field(None, description="Building grade")
#     global_condition: Optional[str] = Field(
#         None, alias="globalCondition", description="Global condition"
#     )

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}


# class ActDataScoutExport(BaseModel):
#     """Final export structure for assessed values site"""

#     parcel_info: ParcelInfo = Field(..., alias="parcelInfo")
#     owner_info: OwnerInfo = Field(..., alias="ownerInfo")
#     current_value: CurrentValue = Field(..., alias="currentValue")
#     land_description: Optional[List[LandDescription]] = Field(
#         None, alias="landDescription"
#     )
#     sales_info: Optional[List[SalesInfo]] = Field(None, alias="salesInfo")
#     pictures: Optional[List[Picture]] = None
#     building_info: Optional[BuildingInfo] = Field(None, alias="buildingInfo")
#     building_areas: Optional[List[BuildingAreas]] = Field(
#         None, alias="buildingAreas"
#     )
#     extra_features: Optional[List[ExtraFeatures]] = Field(
#         None, alias="extraFeatures"
#     )
#     assessment_history: Optional[List[AssessmentHistory]] = Field(
#         None, alias="assessmentHistory"
#     )

#     class Config:
#         populate_by_name = True
#         json_encoders = {datetime: lambda v: v.isoformat()}

#     @classmethod
#     def from_raw(cls, raw_data: dict, source_url: str = None) -> "ActDataScoutExport":
#         """
#         Factory method to transform Clstron Town Report data stro nested ActDataScoutExport structure.
#         Handles parsing of parcel IDs, addresses, and conversion of flat data stro relational objects.
#         """

#         # Helper function to parse mailing address stro components
#         def parse_address(addr: str) -> tuple:
#             """Parse '73 JUNCTION SQUARE DRIVECONCORD, MA 01742' stro street, city, state, zip"""
#             street = city = state = zip_code = ""
#             if not addr:
#                 return street, city, state, zip_code

#             # Extract zip code (5 digits at end)
#             zip_match = re.search(r"(\d{5})$", addr.strip())
#             if zip_match:
#                 zip_code = zip_match.group(1)
#                 addr_no_zip = addr[:zip_match.start()].strip()

#                 # Extract state (2-letter code before zip)
#                 state_match = re.search(r"[,\s]\s*([A-Z]{2})\s*$", addr_no_zip)
#                 if state_match:
#                     state = state_match.group(1)
#                     addr_no_state = addr_no_zip[:state_match.start()].strip()

#                     # Split street and city using street suffix detection
#                     street_suffixes = [
#                         "DRIVE", "DR", "STREET", "ST", "AVENUE", "AVE", "ROAD", "RD",
#                         "LANE", "LN", "COURT", "CT", "PLACE", "PL", "SQUARE", "SQ",
#                         "PARKWAY", "PKWY", "BOULEVARD", "BLVD", "TERRACE", "TER",
#                         "CIRCLE", "CIR", "WAY", "TRAIL", "TRL"
#                     ]

#                     addr_upper = addr_no_state.upper()
#                     split_pos = -1

#                     # Find split after the last street suffix
#                     for suffix in street_suffixes:
#                         pattern = f"{re.escape(suffix)}"
#                         for match in re.finditer(pattern, addr_upper):
#                             pos = match.end()
#                             if pos < len(addr_no_state) - 1:
#                                 split_pos = max(split_pos, pos)

#                     if split_pos > 0:
#                         street = addr_no_state[:split_pos].strip()
#                         city = addr_no_state[split_pos:].strip()
#                     else:
#                         # Fallback: assume last word is city
#                         parts = addr_no_state.rsplit(" ", 1)
#                         if len(parts) == 2:
#                             street, city = parts
#                         else:
#                             street = addr_no_state

#             return street, city, state, zip_code

#         # Extract parcel ID from meta_right (e.g., "MBLU 1/ 535/ /PID: 2")
#         parcel_id = ""
#         meta_right = raw_data.get("meta_right", "")
#         if meta_right:
#             pid_match = re.search(r"PID:\s*(\d+)", meta_right)
#             if pid_match:
#                 parcel_id = pid_match.group(1)

#         # Parse map/block/lot from property_information.map_block_lot_unit
#         map_block_lot = raw_data.get("property_information", {}).get("map_block_lot_unit", "")
#         map_parts = [p.strip() for p in map_block_lot.split("/")] if map_block_lot else []
#         map_id = map_parts[0] if len(map_parts) > 0 else None
#         block = map_parts[1] if len(map_parts) > 1 else None
#         lot_id = map_parts[2] if len(map_parts) > 2 else None

#         # Clean physical address (e.g., "26 - 38HIGH ST" -> "26-38 HIGH ST")
#         physical_address = raw_data.get("property_information", {}).get("physical_address", "")
#         if physical_address:
#             physical_address = re.sub(r"\s*-\s*", "-", physical_address)
#             physical_address = re.sub(r"(\d)([A-Z])", r"\1 \2", physical_address)
#             physical_address = re.sub(r"\s+", " ", physical_address).strip()

#         # Parse mailing address
#         mailing_addr = raw_data.get("property_owner", {}).get("mailing_address", "")
#         street, city, state, zip_code = parse_address(mailing_addr)

#         # Get current assessment (first item)
#         current_assessment_list = raw_data.get("current_assessment", [])
#         current_assessment = current_assessment_list[0] if current_assessment_list else {}

#         # Get commercial building info (first item)
#         commercial_buildings = raw_data.get("commercial_buildings", [])
#         commercial_building = commercial_buildings[0] if commercial_buildings else {}

#         # Build lists using list comprehensions
#         land_descriptions = [
#             LandDescription(
#                 landType=row.get("land_use"),
#                 zoning=row.get("zone"),
#                 code=row.get("use_code"),
#                 units=row.get("size"),
#             )
#             for row in raw_data.get("land_rows", [])
#         ]

#         sales_info = [
#             SalesInfo(
#                 saleDate=transfer.get("deed_date"),
#                 book=transfer.get("book"),
#                 page=transfer.get("page"),
#                 validCode=transfer.get("validity_code"),
#                 salePrice=transfer.get("est_sale"),
#                 buyerName=transfer.get("owner"),
#             )
#             for transfer in raw_data.get("deed_transfers", [])
#         ]

#         extra_features = [
#             ExtraFeatures(
#                 code=feature.get("code"),
#                 description=feature.get("description"),
#                 size=feature.get("size"),
#                 assessedValue=feature.get("assessed_value"),
#             )
#             for feature in raw_data.get("outbuildings", [])
#         ]

#         assessment_history = [
#             AssessmentHistory(
#                 fiscalYear=hist.get("year"),
#                 landValue=hist.get("land"),
#                 totalValue=hist.get("total"),
#                 improvements=hist.get("improvements"),
#             )
#             for hist in raw_data.get("assessment_history", [])
#         ]

#         # Create BuildingInfo if data exists
#         building_info = None
#         if commercial_building:
#             building_info = BuildingInfo(
#                 builtYear=commercial_building.get("year_built"),
#                 totalLivingArea=commercial_building.get("finished_area"),
#             )

#         # Prepare owner list
#         owner_name = raw_data.get("property_owner", {}).get("name", "")
#         owners = owner_name.split("&").strip() if owner_name else []

#         return cls(
#             parcelInfo=ParcelInfo(
#                 type=raw_data.get("property_owner", {}).get("parcel_use"),
#                 location=physical_address,
#                 parcelId=parcel_id,
#                 mapId=map_id,
#                 block=block,
#                 lotId=lot_id,
#                 lotSize=raw_data.get("property_information", {}).get("size_acres"),
#             ),
#             ownerInfo=OwnerInfo(
#                 owners=owners,
#                 ownerName=owner_name,
#                 street=street,
#                 city=city,
#                 state=state,
#                 zip=zip_code,
#             ),
#             currentValue=CurrentValue(
#                 year=current_assessment.get("year"),
#                 land=current_assessment.get("land"),
#                 total=current_assessment.get("total"),
#                 improvements=current_assessment.get("improvements"),
#             ),
#             landDescription=land_descriptions or None,
#             salesInfo=sales_info or None,
#             pictures=None,
#             buildingInfo=building_info,
#             buildingAreas=None,
#             extraFeatures=extra_features or None,
#             assessmentHistory=assessment_history or None,
#         )


import re
from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


# --- Sub-models (ensure these are defined) ---
class ParcelInfo(BaseModel):
    type: Optional[str] = None
    location: Optional[str] = None
    parcelId: Optional[str] = None
    mapId: Optional[str] = None
    block: Optional[str] = None
    lotId: Optional[str] = None
    units: Optional[str] = None
    lotSize: Optional[str] = None


class OwnerInfo(BaseModel):
    owners: List[str] = Field(default_factory=list)
    ownerName: Optional[str] = None
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None


class CurrentValue(BaseModel):
    year: Optional[str] = None
    land: Optional[float] = None
    total: Optional[float] = None
    improvements: Optional[float] = None


class LandDescription(BaseModel):
    landType: Optional[str] = None
    zoning: Optional[str] = None
    code: Optional[str] = None
    size: Optional[float] = None  # Changed to float
    units: Optional[str] = None


class SalesInfo(BaseModel):
    saleDate: Optional[str] = None
    book: Optional[str] = None
    page: Optional[str] = None
    validCode: Optional[str] = None
    salePrice: Optional[float] = None  # Changed to float
    buyerName: Optional[str] = None


class Picture(BaseModel):
    picture: Optional[str] = None
    pictureType: Optional[str] = None


class BuildingInfo(BaseModel):
    builtYear: Optional[str] = None
    totalLivingArea: Optional[float] = None
    style: Optional[str] = None
    model: Optional[str] = None
    stories: Optional[str] = None
    foundation: Optional[str] = None
    roofMaterial: Optional[str] = None
    frame: Optional[str] = None
    primaryExtWalls: Optional[str] = None
    primaryIntWalls: Optional[str] = None
    primaryFloorCover: Optional[str] = None
    acType: Optional[str] = None
    heatingFuelType: Optional[str] = None
    remodeledYear: Optional[str] = None
    heatingSystem: Optional[str] = None
    bedrooms: Optional[str] = None
    occupancy: Optional[str] = None
    grade: Optional[str] = None
    globalCondition: Optional[str] = None
    
    
    @classmethod
    def from_label_value_pairs(cls, data: list[dict]) -> "BuildingInfo":
        """
        Parse a list of {"label": ..., "value": ...} dictionaries into a BuildingInfo instance.
        
        Args:
            data: List of dictionaries with "label" and "value" keys
            
        Returns:
            BuildingInfo instance
        """
        # Mapping from data labels to model field names
        label_to_field = {
            "Year Built:": "builtYear",
            "Living Area:": "totalLivingArea",
            "Style:": "style",
            "Model:": "model",
            "Stories:": "stories",
            "Foundation:": "foundation",
            "Roof:": "roofMaterial",
            "Structural Frame:": "frame",
            "Exterior Wall:": "primaryExtWalls",
            "Interior Wall:": "primaryIntWalls",
            "Interior Floor:": "primaryFloorCover",
            "A/C Type:": "acType",
            "Heat Fuel 1:": "heatingFuelType",
            # Note: Heat Fuel 2 is not mapped as model only has one heatingFuelType field
        }
        
        # Fields that need numeric conversion
        numeric_fields = {"totalLivingArea"}
        
        parsed_data = {}
        for item in data:
            label = item.get("label", "").strip()
            raw_value = item.get("value", "")
            
            if label in label_to_field:
                field_name = label_to_field[label]
                value = raw_value.strip() if raw_value else ""
                
                # Handle numeric conversion
                if field_name in numeric_fields:
                    try:
                        cleaned = value.replace(",", "")
                        parsed_data[field_name] = float(cleaned) if cleaned and cleaned != "N/A" else None
                    except (ValueError, TypeError):
                        parsed_data[field_name] = None
                else:
                    # For string fields, use value as is or None if "N/A"/empty
                    parsed_data[field_name] = value if value and value != "N/A" else None
        
        return cls(**parsed_data)


class BuildingAreas(BaseModel):
    code: Optional[str] = None
    description: Optional[str] = None
    levelDescription: Optional[str] = None
    livingArea: Optional[float] = None  # Changed to float
    grossArea: Optional[float] = None  # Changed to float


class ExtraFeatures(BaseModel):
    code: Optional[str] = None
    description: Optional[str] = None
    size: Optional[str] = None
    assessedValue: Optional[float] = None  # Changed to float


class AssessmentHistory(BaseModel):
    fiscalYear: Optional[str] = None
    landValue: Optional[float] = None  # Changed to float
    totalValue: Optional[float] = None  # Changed to float
    improvements: Optional[float] = None  # Changed to float


# --- Main Export Model ---
class ActDataScoutExport(BaseModel):
    """Final export structure for assessed values site"""

    parcel_info: Optional[ParcelInfo] = Field(None, alias="parcelInfo")
    owner_info: Optional[OwnerInfo] = Field(None, alias="ownerInfo")
    current_value: Optional[CurrentValue] = Field(None, alias="currentValue")
    land_description: Optional[List[LandDescription]] = Field(
        None, alias="landDescription"
    )
    sales_info: Optional[List[SalesInfo]] = Field(None, alias="salesInfo")
    pictures: Optional[List[Picture]] = None
    building_info: Optional[BuildingInfo] = Field(None, alias="buildingInfo")
    building_areas: Optional[List[BuildingAreas]] = Field(
        None, alias="buildingAreas"
    )
    extra_features: Optional[List[ExtraFeatures]] = Field(
        None, alias="extraFeatures"
    )
    assessment_history: Optional[List[AssessmentHistory]] = Field(
        None, alias="assessmentHistory"
    )

    class Config:
        populate_by_name = True
        json_encoders = {datetime: lambda v: v.isoformat()}

    @staticmethod
    def _clean_currency(value: Any) -> Optional[float]:
        """Convert currency string to float"""
        if not value:
            return None
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            cleaned = value.replace("$", "").replace(",", "").strip()
            try:
                return float(cleaned) if cleaned else None
            except ValueError:
                return None
        return None

    @staticmethod
    def _clean_number(value: Any) -> Optional[float]:
        """Convert number string to float"""
        if not value:
            return None
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            cleaned = value.replace(",", "").strip()
            try:
                return float(cleaned) if cleaned else None
            except ValueError:
                return None
        return None

    @staticmethod
    def _parse_address(full_address: str) -> tuple:
        """Parse full address into street, city, state, zip components"""
        street, city, state, zip_code = "", "", "", ""

        if not full_address or not isinstance(full_address, str):
            return street, city, state, zip_code

        # Extract ZIP (5 digits at end)
        zip_match = re.search(r"(\d{5})$", full_address.strip())
        if zip_match:
            zip_code = zip_match.group(1)
            addr_no_zip = full_address[: zip_match.start()].strip()

            # Extract state (2-letter code before zip)
            state_match = re.search(r",\s*([A-Z]{2})\s*$", addr_no_zip)
            if state_match:
                state = state_match.group(1)
                addr_no_state = addr_no_zip[: state_match.start()].strip()

                # Split street and city - look for common patterns
                # Format is typically "STREET ADDRESS CITY" or "STREET\nCITY"
                if "\n" in addr_no_state:
                    parts = addr_no_state.split("\n")
                    street = parts[0].strip()
                    city = parts[-1].strip()
                else:
                    # Try to find a city name (heuristic: last word or two)
                    # Common approach: split at last space before city name
                    # This is a simplified parser - may need refinement for edge cases
                    parts = addr_no_state.rsplit(" ", 1)
                    if len(parts) == 2:
                        street = parts[0].strip()
                        city = parts[1].strip()
                    else:
                        street = addr_no_state

        return street, city, state, zip_code

    @staticmethod
    def _parse_mblu(mblu_str: str) -> tuple:
        """Parse Map/Block/Lot/Unit string into components"""
        map_id = block = lot_id = units = ""

        if not mblu_str or not isinstance(mblu_str, str):
            return map_id, block, lot_id, units

        # Split by slash
        parts = [p.strip() for p in mblu_str.split("/") if p.strip()]

        if len(parts) >= 1:
            map_id = parts[0]
        if len(parts) >= 2:
            block = parts[1]
        if len(parts) >= 3:
            lot_id = parts[2]
        if len(parts) >= 4:
            units = parts[3]

        return map_id, block, lot_id, units
    
    def _extract_pid(text):
        """Extract PID from 'MBLU 1/ 535/ / \\n            PID: 2'"""
        if not text:
            return ""
        match = re.search(r'PID:\s*(\d+)', text)
        return match.group(1) if match else ""

    @classmethod
    def from_raw(
        cls, raw_data: Any, source_url: str = None
    ) -> "ActDataScoutExport":
        """
        Factory method to transform raw data into nested ActDataScoutExport structure.
        Handles parsing of parcel IDs, addresses, currency values, and other data.
        """

        # Handle if raw_data is a list
        if isinstance(raw_data, list):
            if len(raw_data) == 0:
                raise ValueError("Empty raw_data list")
            raw_data = raw_data[0]  # Take first element

        # Ensure raw_data is a dict
        if not isinstance(raw_data, dict):
            raise ValueError(
                "raw_data must be a dictionary or list of dictionaries"
            )

        # --- Parse Owner Info ---
        parcel_type = ''
        
        owner_info = None
        if "ownerInfo" in raw_data and raw_data["ownerInfo"]:
            owner_raw = (
                raw_data["ownerInfo"][0]
                if isinstance(raw_data["ownerInfo"], list)
                else raw_data["ownerInfo"]
            )

            # Parse the full address into components
            full_addr = owner_raw.get("fullAddress", "")
            street, city, state, zip_code = cls._parse_address(full_addr)
            parcel_type = owner_raw.get("parcelType", "")

            # Handle owners list
            owner_name = owner_raw.get("ownerName", "")
            owners = []
            if owner_name:
                # Split on common separators
                owner_parts = re.split(
                    r"\s*&\s*|\s+AND\s+|\s*/\s+",
                    owner_name,
                    flags=re.IGNORECASE,
                )
                owners = [o.strip() for o in owner_parts if o.strip()]

            owner_info = OwnerInfo(
                owners=owners,
                ownerName=owner_name,
                street=street,
                city=city,
                state=state,
                zip=zip_code,
            )

        # --- Parse Parcel Info ---
        parcel_info = None
        if "parcelInfo" in raw_data and raw_data["parcelInfo"]:
            parcel_raw = (
                raw_data["parcelInfo"][0]
                if isinstance(raw_data["parcelInfo"], list)
                else raw_data["parcelInfo"]
            )

            # Parse MBLU
            map_id, block, lot_id, units = cls._parse_mblu(
                parcel_raw.get("mapId", "")
            )

            # Clean location address
            location = parcel_raw.get("location", "")
            if location:
                location = re.sub(r"\s+", " ", location).strip()
            pid_text = raw_data.get("rawHeader")
            parcel_info = ParcelInfo(
                type=parcel_type,  # Try both locations
                location=location,
                parcelId=cls._extract_pid(pid_text),
                mapId=map_id,
                block=block,
                lotId=lot_id,
                units=units,
                lotSize=parcel_raw.get("lotSize"),
            )

        # --- Parse Current Value ---
        current_value = None
        if "currentValue" in raw_data and raw_data["currentValue"]:
            cv_raw = (
                raw_data["currentValue"][0]
                if isinstance(raw_data["currentValue"], list)
                else raw_data["currentValue"]
            )

            current_value = CurrentValue(
                year=cv_raw.get("year"),
                land=cls._clean_currency(cv_raw.get("land")),
                total=cls._clean_currency(cv_raw.get("total")),
                improvements=cls._clean_currency(cv_raw.get("improvements")),
            )

        # --- Parse Land Description ---
        land_description = None
        if "landDescription" in raw_data and raw_data["landDescription"]:
            land_description = []
            for ld_raw in raw_data["landDescription"]:
                land_description.append(
                    LandDescription(
                        landType=ld_raw.get("landType"),
                        zoning=ld_raw.get("zoning"),
                        code=ld_raw.get("code"),
                        size=cls._clean_number(ld_raw.get("size")),
                        units=ld_raw.get("units"),
                    )
                )

        # --- Parse Sales Info ---
        sales_info = None
        if "salesInfo" in raw_data and raw_data["salesInfo"]:
            sales_info = []
            for si_raw in raw_data["salesInfo"]:
                sales_info.append(
                    SalesInfo(
                        saleDate=si_raw.get("saleDate"),
                        book=si_raw.get("book"),
                        page=si_raw.get("page"),
                        validCode=si_raw.get("validCode"),
                        salePrice=cls._clean_currency(si_raw.get("salePrice")),
                        buyerName=si_raw.get("buyerName"),
                    )
                )

        # --- Parse Pictures ---
        pictures = None
        if "pictures" in raw_data and raw_data["pictures"]:
            pictures = []
            for pic_raw in raw_data["pictures"]:
                pictures.append(
                    Picture(
                        picture=pic_raw.get("picture"),
                        pictureType=pic_raw.get("pictureType"),
                    )
                )

        # --- Parse Building Info ---
        building_info = None
        if "buildingFeatures" in raw_data and raw_data["buildingFeatures"]:
            bi_raw = (
                raw_data["buildingFeatures"]
                if isinstance(raw_data["buildingFeatures"], list)
                else raw_data["buildingFeatures"]
            )
            building_info = BuildingInfo.from_label_value_pairs(bi_raw)

        # --- Parse Building Areas ---
        building_areas = None
        if "buildingAreas" in raw_data and raw_data["buildingAreas"]:
            # Filter only rows that have numeric codes (actual area data)
            # Skip header rows where code looks like a label
            building_areas = []
            for ba_raw in raw_data["buildingAreas"]:
                code = ba_raw.get("code", "")
                # Skip rows where code is a label like "Year Built:" or "Living Area:"
                if (
                    code
                    and code.endswith(":")
                    or code in ["BAS", "CAN", "FOP", "UBM", "ULP"]
                ):
                    # These are the actual building area rows
                    building_areas.append(
                        BuildingAreas(
                            code=code,
                            description=ba_raw.get("description"),
                            levelDescription=ba_raw.get("levelDescription"),
                            livingArea=cls._clean_number(
                                ba_raw.get("livingArea")
                            ),
                            grossArea=cls._clean_number(
                                ba_raw.get("grossArea")
                            ),
                        )
                    )

        # --- Parse Extra Features ---
        extra_features = None
        if "extraFeatures" in raw_data and raw_data["extraFeatures"]:
            extra_features = []
            for ef_raw in raw_data["extraFeatures"]:
                extra_features.append(
                    ExtraFeatures(
                        code=ef_raw.get("code"),
                        description=ef_raw.get("description"),
                        size=ef_raw.get("size"),
                        assessedValue=cls._clean_currency(
                            ef_raw.get("assessedValue")
                        ),
                    )
                )

        # --- Parse Assessment History ---
        assessment_history = None
        if "assessmentHistory" in raw_data and raw_data["assessmentHistory"]:
            assessment_history = []
            for ah_raw in raw_data["assessmentHistory"]:
                assessment_history.append(
                    AssessmentHistory(
                        fiscalYear=ah_raw.get("fiscalYear"),
                        landValue=cls._clean_currency(ah_raw.get("landValue")),
                        totalValue=cls._clean_currency(
                            ah_raw.get("totalValue")
                        ),
                        improvements=cls._clean_currency(
                            ah_raw.get("improvements")
                        ),
                    )
                )

        # Create and return the final export object
        return cls(
            parcelInfo=parcel_info,
            ownerInfo=owner_info,
            currentValue=current_value,
            landDescription=land_description,
            salesInfo=sales_info,
            pictures=pictures,
            buildingInfo=building_info,
            buildingAreas=building_areas,
            extraFeatures=extra_features,
            assessmentHistory=assessment_history,
        )
