import asyncio
import json
from typing import Any, Dict, List

from crawl4ai import CrawlerRunConfig
from playwright.async_api import BrowserContext, Page
from pydantic import BaseModel

from models.sites.arcgis_property import ArcgisPropertyExport
from services.strategy_factory import register_strategy

from .base_strategy import BaseExtractionStrategy


@register_strategy
class ArcgisPropertyStrategy(BaseExtractionStrategy):
    """
    Strategy for ArcGIS Experience-based property search
    Handles PBF-encoded API responses by intercepting network requests
    """

    @property
    def site_name(self) -> str:
        return "arcgis_property"

    @property
    def base_url(self) -> str:
        return "https://experience.arcgis.com/experience/ea9594610c4f47babfc4f2ba91f0eef4"

    @property
    def schema(self) -> Dict[str, Any]:
        """
        Minimal schema since we're intercepting API responses
        rather than scraping DOM
        """
        return {
            "name": "ArcGIS Property Search",
            "baseSelector": "body",  # Not used for API interception
            "fields": [],
        }

    @property
    def export_model_class(self) -> type[BaseModel]:
        return ArcgisPropertyExport

    def get_crawler_config(self) -> CrawlerRunConfig:
        """Configure for API interception"""
        from crawl4ai.async_configs import CacheMode, CrawlerRunConfig

        return CrawlerRunConfig(
            cache_mode=CacheMode.DISABLED,
            magic=True,  # Enable request interception
            process_iframes=True,
            timeout=30000,
        )

    def get_browser_config(self):
        return super().get_browser_config(
            {
                "viewport_width": 1280,
                "viewport_height": 720,
            }
        )

    def map_to_model(
        self, raw_data: List[Dict[str, Any]], source_url: str
    ) -> List[ArcgisPropertyExport]:
        """
        Map API response data to Pydantic models
        """
        return [
            ArcgisPropertyExport.from_raw(item, source_url) for item in raw_data
        ]

    async def interact(
        self, page: Page, context: BrowserContext, query: str
    ) -> Page:
        """
        Intercept ArcGIS API calls and extract data from responses
        """
        # Initialize storage for intercepted data
        # intercepted_data = []

        # # Enable network interception
        # await page.route(
        #     "**/*",
        #     lambda route, request: self._intercept_api(
        #         route, request, intercepted_data
        #     ),
        # )

        # Wait for and click the dropdown button
        dropdown_button = await page.wait_for_selector(
            'button[data-testid="dropdownBtn"]',
            # timeout=10000,
            state="visible",
        )

        # Click to open the popover
        await dropdown_button.click()
        await asyncio.sleep(1)
        # Wait for popover to appear (listbox role)
        await page.wait_for_selector(
            '[role="listbox"]', timeout=5000, state="visible"
        )

        # Press Down arrow to select first item
        await page.keyboard.press("ArrowDown")

        # Press Enter to confirm selection
        await page.keyboard.press("Enter")

        # Wait for any dynamic loading after selection
        await page.wait_for_timeout(1000)
        # --- END Dropdown interaction ---

        # Perform search with 2-letter combination
        search_input = await page.wait_for_selector(
            'input[placeholder*="search"]', timeout=10000
        )
        await search_input.fill(query)
        await search_input.press("Enter")

        # Wait for API responses
        await page.wait_for_timeout(3000)

        # Click first result to get details (if results exist)
        try:
            first_result = await page.wait_for_selector(
                ".feature-list-item:first-child", timeout=5000
            )
            await first_result.click()

            # Wait for details panel
            await page.wait_for_selector(".details-panel", timeout=5000)
            await page.wait_for_timeout(2000)

        except Exception as e:
            print(f"[Details] No details page available or error: {e}")

        # Store intercepted data for extraction
        # self._intercepted_data = intercepted_data
        return page

    async def _intercept_api(self, route, request, storage: List[Dict]):
        """
        Intercept ArcGIS REST API calls and extract JSON data
        """
        # Continue the request
        response = await route.continue_()

        # Check if this is a property search/details API call
        url = request.url
        if "FeatureServer" in url and "query" in url:
            try:
                # Try to get JSON response (ArcGIS may support f=json param)
                json_url = (
                    url.replace("f=pbf", "f=json")
                    if "f=pbf" in url
                    else url + "&f=json"
                )

                # Fetch as JSON using page context
                json_response = await request.frame.goto(json_url)
                if json_response:
                    data = await json_response.json()

                    # Extract features
                    features = data.get("features", [])
                    for feature in features:
                        attributes = feature.get("attributes", {})
                        if attributes:
                            storage.append(attributes)

            except Exception as e:
                print(f"[Intercept] Failed to parse API response: {e}")

        return response

    def get_hook(self, query: str):
        """
        Override hook to inject intercepted data
        """

        async def after_goto_hook(
            page: Page,
            context: BrowserContext,
            url: str,
            response: dict,
            **kwargs,
        ) -> Page:
            print(f"[HOOK] Navigated to {url}")

            # Perform interaction and data interception
            await self.interact(page, context, query)

            # Inject intercepted data into page for extraction
            if hasattr(self, "_intercepted_data"):
                await page.evaluate(
                    f"window.__interceptedData = {json.dumps(self._intercepted_data)};"
                )

            return page

        return after_goto_hook
