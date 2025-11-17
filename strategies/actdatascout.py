import asyncio
import json
from typing import Any

from crawl4ai import AsyncWebCrawler, CrawlResult

from models.sites.actdatascout import ActDataScoutExport
from services.strategy_factory import register_strategy
from strategies.base_strategy import BaseExtractionStrategy
from utils.constant import DataSource
from utils.converters import ConverterFactory


@register_strategy
class ActDataScoutStrategy(BaseExtractionStrategy):
    @property
    def export_model_class(self):
        return ActDataScoutExport

    def map_to_model(
        self, raw_data: list[dict[str, Any]], source_url: str
    ) -> list[ActDataScoutExport]:
        """
        Transform flat source data into nested Pydantic models
        """
        mapped = []
        for item in raw_data:
            try:
                # Validate raw data first (optional but recommended)
                # raw_model = AssessedValuesExport(**item)

                # Transform to nested export structure
                export_model = ActDataScoutExport.from_raw(item, source_url)
                mapped.append(export_model)
            except Exception as e:
                print(
                    f"[Mapping Error] Failed to map item {item.get('Keyno', 'unknown')}: {e}"
                )
                continue

        return mapped

    def get_browser_config(self, config: dict[str, Any] = None):
        return super().get_browser_config(config)

    def get_crawler_config(self, config: dict[str, Any] = None):
        return super().get_crawler_config(config)

    @property
    def site_name(self) -> str:
        return "actdatascout"

    @property
    def base_url(self) -> str:
        return "https://www.actdatascout.com/RealProperty/Massachusetts/Clinton"

    async def interact(self, page, context, url, query):
        """Search for products on Amazon"""
        print(f"[HOOK] after_goto - Successfully loaded: {url}")

        try:
            # Wait for search box to be available
            search_box = await page.wait_for_selector("#LastName")

            # Type the search query
            await search_box.fill(query)

            # Get the search button and prepare for navigation
            search_button = await page.wait_for_selector(
                "#RPNameSubmit", timeout=1000
            )

            # Click with navigation waiting
            await search_button.click()

            await asyncio.sleep(10)

            # Wait for search results to load
            await page.wait_for_selector(
                "#RealPropertyResultsTable_wrapper", timeout=20000
            )
            view_button = await page.wait_for_selector(
                "#RealPropertyResultsTable button:has-text('View')",
                timeout=20000,
            )
            await view_button.click()
            # await page.wait_for_selector("#printArea", timeout=20000)
            print("[HOOK] Search completed and results loaded!")

        except Exception as e:
            print(f"[HOOK] Error during search operation: {str(e)}")

        return page

    async def extra_step(self, crawler: AsyncWebCrawler):
        """Additional step after initial extraction"""
        print("[EXTRA STEP] Starting additional extraction step...")
        detail_crawler_config = self.get_crawler_config().clone(
            wait_for="css:#printArea", session_id=self.site_name, js_only=True
        )

        detail_result: CrawlResult = await crawler.arun(
            url="https://www.actdatascout.com/RealProperty/ParcelView",
            config=detail_crawler_config,
        )

        d = []
        data = detail_result.extracted_content
        i = 5
        d.append(json.loads(data)[0])
        js_code = """
        const nextBtn = document.querySelector('a[title="Next"][href*="/ParcelViewNext"]');
        nextBtn.click()
        """
        detail_crawler_config = self.get_crawler_config().clone(
            wait_for="css:#printArea",
            session_id=self.site_name,
            js_only=True,
            js_code=js_code,
        )
        while i > 0:
            detail_result: CrawlResult = await crawler.arun(
                url="https://www.actdatascout.com/RealProperty/ParcelViewNext",
                config=detail_crawler_config,
            )
            data = detail_result.extracted_content
            d.append(json.loads(data)[0])
            i -= 1
        # Get raw data from converter
        # with open("data.json", "w") as f:
        #     json.dump(d, f, indent=2)
        raw_data = ConverterFactory.convert(DataSource.SCHEMA, d)
        # print(raw_data)
        # # Map to Pydantic models using strategy
        return raw_data
