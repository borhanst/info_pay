import asyncio
from typing import Any

from playwright.async_api import BrowserContext, Page
from pydantic import BaseModel

from models.sites.assessedvalues import (
    AssessedValuesExport,
)
from services.strategy_factory import register_strategy
from strategies.base_strategy import BaseExtractionStrategy


@register_strategy
class AssessedValuesStrategy(BaseExtractionStrategy):
    @property
    def site_name(self) -> str:
        return "assessedvalues2"

    @property
    def base_url(self) -> str:
        return "https://www.assessedvalues2.com/SearchPage.aspx?jurcode=42"

    @property
    def export_model_class(self) -> type[BaseModel]:
        return AssessedValuesExport

    def map_to_model(
        self, raw_data: list[dict[str, Any]], source_url: str
    ) -> list[AssessedValuesExport]:
        """
        Transform flat source data into nested Pydantic models
        """
        mapped = []
        for item in raw_data:
            try:
                # Validate raw data first (optional but recommended)
                # raw_model = AssessedValuesExport(**item)

                # Transform to nested export structure
                export_model = AssessedValuesExport.from_raw(
                    item, source_url
                )
                mapped.append(export_model)
            except Exception as e:
                print(
                    f"[Mapping Error] Failed to map item {item.get('Keyno', 'unknown')}: {e}"
                )
                continue

        return mapped

    @property
    def schema(self) -> dict:
        return {
            "name": "Property Search Results",
            "baseSelector": "table#ctl00_MainContent_Table1 tbody tr:nth-child(n+2)",
            "fields": [
                {
                    "name": "Keyno",
                    "selector": "td:nth-child(1)",
                    "type": "text",
                },
                {"name": "Map", "selector": "td:nth-child(2)", "type": "text"},
                {
                    "name": "Parcel",
                    "selector": "td:nth-child(3)",
                    "type": "text",
                },
                {"name": "Ext", "selector": "td:nth-child(4)", "type": "text"},
                {"name": "Ty", "selector": "td:nth-child(5)", "type": "text"},
                {
                    "name": "Owner",
                    "selector": "td:nth-child(6)",
                    "type": "text",
                },
                {"name": "StNo", "selector": "td:nth-child(7)", "type": "text"},
                {
                    "name": "StNo2",
                    "selector": "td:nth-child(8)",
                    "type": "text",
                },
                {
                    "name": "Street",
                    "selector": "td:nth-child(9)",
                    "type": "text",
                },
                {
                    "name": "Class",
                    "selector": "td:nth-child(10)",
                    "type": "text",
                },
                {
                    "name": "Book",
                    "selector": "td:nth-child(11)",
                    "type": "text",
                },
                {
                    "name": "Page",
                    "selector": "td:nth-child(12)",
                    "type": "text",
                },
                {
                    "name": "AssdVal",
                    "selector": "td:nth-child(13)",
                    "type": "text",
                },
                {
                    "name": "Card_PDF",
                    "selector": "td:nth-child(14) a",
                    "type": "attribute",
                    "attribute": "href",
                },
            ],
        }

    async def interact(
        self, page: Page, context: BrowserContext, url, query: str
    ) -> Page:
        """Search for products on Amazon"""
        print(f"[HOOK] after_goto - Successfully loaded: {url}")

        try:
            began_button = await page.wait_for_selector(
                "#ctl00_MainContent_BtnSearch", timeout=1000
            )
            await began_button.click()
            # Wait for search box to be available
            search_box = await page.wait_for_selector(
                "#ctl00_MainContent_TxtOwner", timeout=2000
            )

            # Type the search query
            await search_box.fill(query)

            # Get the search button and prepare for navigation
            search_button = await page.wait_for_selector(
                "#ctl00_MainContent_BtnSearch", timeout=1000
            )

            # Click with navigation waiting
            await search_button.click()

            await asyncio.sleep(2)

            # Wait for search results to load
            await page.wait_for_selector(
                "#ctl00_MainContent_Table1 tbody", timeout=20000
            )
            print("[HOOK] Search completed and results loaded!")

        except Exception as e:
            print(f"[HOOK] Error during search operation: {str(e)}")

        return page
