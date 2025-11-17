import json
from typing import List

from crawl4ai import (
    AsyncWebCrawler,
    CacheMode,
    CrawlResult,
    JsonCssExtractionStrategy,
)
from crawl4ai.async_configs import BrowserConfig, CrawlerRunConfig
from pydantic import BaseModel


from strategies.base_strategy import BaseExtractionStrategy
from utils.constant import DataSource
from utils.converters import ConverterFactory


class CrawlError(Exception):
    pass


class BaseCrawlerService:
    """Generic service that handles extraction and Pydantic mapping"""

    def __init__(
        self,
        browser_config: BrowserConfig = None,
        data_source: DataSource = DataSource.SCHEMA,
    ):
        self.browser_config = browser_config or BrowserConfig(headless=False)
        self.data_source = data_source
        self.result: CrawlResult = None
        

    async def extract(
        self,
        url: str,
        query: str,
        strategy: BaseExtractionStrategy,
    ) -> List[BaseModel]:
        """
        Extract and map to Pydantic models

        Returns:
            List of Pydantic model instances
        """
        crawler_config = self._build_crawler_config(strategy)

        async with AsyncWebCrawler(config=self.browser_config) as crawler:
            crawler.crawler_strategy.set_hook(
                "after_goto", strategy.get_hook(query)
            )

            self.result = await crawler.arun(url=url, config=crawler_config)

            print(self.result.url)

            if not self.result.success:
                raise CrawlError(f"Crawl failed: {self.result.error_message}")

            raw_data = await strategy.extra_step(crawler)
            return strategy.map_to_model(raw_data, url)

    def _build_crawler_config(
        self, strategy: BaseExtractionStrategy
    ) -> CrawlerRunConfig:
        """Build crawler config based on data source"""
        base_config = {
            "cache_mode": CacheMode.DISABLED,
            "remove_overlay_elements": True,
            "session_id": strategy.site_name,
        }

        if self.data_source == DataSource.SCHEMA:
            base_config["extraction_strategy"] = JsonCssExtractionStrategy(
                schema=strategy.schema
            )
        elif self.data_source == DataSource.TABLE:
            base_config["process_iframes"] = True

        return CrawlerRunConfig(**base_config)







class ActDataScoutCrawlerService:
    """Generic service that handles extraction and Pydantic mapping"""

    def __init__(
        self,
        browser_config: BrowserConfig = None,
        data_source: DataSource = DataSource.SCHEMA,
    ):
        self.browser_config = browser_config or BrowserConfig(headless=False)
        self.data_source = data_source
        self.result: CrawlResult = None

    async def extract(
        self,
        url: str,
        query: str,
        strategy: BaseExtractionStrategy,
    ) -> List[BaseModel]:
        """
        Extract and map to Pydantic models

        Returns:
            List of Pydantic model instances
        """
        crawler_config = self._build_crawler_config(strategy)

        async with AsyncWebCrawler(config=self.browser_config) as crawler:
            crawler.crawler_strategy.set_hook(
                "after_goto", strategy.get_hook(query)
            )

            self.result = await crawler.arun(url=url, config=crawler_config)

            print(self.result.url)

            if not self.result.success:
                raise CrawlError(f"Crawl failed: {self.result.error_message}")

            detail_crawler_config = self._build_crawler_config(strategy).clone(
                
                    wait_for= "css:#printArea",
                    session_id= strategy.site_name,
                    js_only=True
            )
            
            detail_result: CrawlResult = await crawler.arun(
                url="https://www.actdatascout.com/RealProperty/ParcelView",
                config=detail_crawler_config,
            )
            
            d = []
            data = detail_result.extracted_content
            i = 20
            d.append(json.loads(data)[0])
            js_code = """
            const nextBtn = document.querySelector('a[title="Next"][href*="/ParcelViewNext"]');
            nextBtn.click()
            """
            detail_crawler_config = self._build_crawler_config(strategy).clone(
                
                    wait_for= "css:#printArea",
                    session_id= strategy.site_name,
                    js_only=True,
                    js_code=js_code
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
            with open("data.json", "w") as f:
                json.dump(d, f, indent=2)
            raw_data = ConverterFactory.convert(self.data_source, d)
            print(raw_data)
            # Map to Pydantic models using strategy
            return strategy.map_to_model(raw_data, url)

    def _build_crawler_config(
        self, strategy: BaseExtractionStrategy
    ) -> CrawlerRunConfig:
        """Build crawler config based on data source"""
        base_config = {
            "cache_mode": CacheMode.DISABLED,
            "remove_overlay_elements": True,
            "session_id": strategy.site_name,
        }

        if self.data_source == DataSource.SCHEMA:
            base_config["extraction_strategy"] = JsonCssExtractionStrategy(
                schema=strategy.schema
            )
        elif self.data_source == DataSource.TABLE:
            base_config["process_iframes"] = True

        return CrawlerRunConfig(**base_config)
