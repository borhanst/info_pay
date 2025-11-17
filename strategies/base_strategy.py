from abc import ABC, abstractmethod
from typing import Any, Awaitable, Callable, Dict, List, Type

from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CacheMode,
    CrawlerRunConfig,
    JsonCssExtractionStrategy,
)
from playwright.async_api import BrowserContext, Page
from pydantic import BaseModel

from utils.schema import SCHEMA


class BaseExtractionStrategy(ABC):
    """Abstract base for all website-specific extraction strategies"""
    
    
    async def extra_step(self, crawler: AsyncWebCrawler):
        """Optional additional extraction step after initial crawl"""
        pass

    @property
    @abstractmethod
    def export_model_class(self) -> Type[BaseModel]:
        """Return the Pydantic model class for this site"""
        pass

    # --- Mapping logic ---

    def map_to_model(
        self, raw_data: List[Dict[str, Any]], source_url: str
    ) -> List[BaseModel]:
        """
        Map raw extracted data to Pydantic models.
        Override for custom mapping logic.
        """
        return [
            self.export_model_class.from_raw(item, source_url)
            if hasattr(self.export_model_class, "from_raw")
            else self.export_model_class(
                **item, source_url=source_url, site_name=self.site_name
            )
            for item in raw_data
        ]

    def get_browser_config(
        self, config: dict[str, Any] | None = None
    ) -> BrowserConfig:
        """Override for site-specific browser settings"""
        _default_config: BrowserConfig = BrowserConfig(
            headless=False,
            # viewport={"width": 1920, "height": 1080},
        )
        if config:
            return _default_config.clone(**config)
        return _default_config

    def get_crawler_config(
        self, config: dict[str, Any] | None = None
    ) -> CrawlerRunConfig:
        """Override for site-specific crawl settings"""
        _default_config = CrawlerRunConfig(
            cache_mode=CacheMode.DISABLED,
            extraction_strategy=JsonCssExtractionStrategy(schema=self.schema),
            # Default timeout - strategies can override
            wait_for="body",
            # timeout=30000,
        )
        if config:
            return _default_config.clone(**config)
        return _default_config

    @property
    @abstractmethod
    def site_name(self) -> str:
        """Unique identifier for the website"""
        pass

    @property
    @abstractmethod
    def base_url(self) -> str:
        """Starting URL for the website"""
        pass

    @property
    def schema(self) -> Dict[str, Any]:
        """JSON CSS extraction schema defining data fields"""
        if self.site_name not in SCHEMA:
            raise ValueError(f"No schema defined for site: {self.site_name}")
        return SCHEMA[self.site_name]

    @abstractmethod
    async def interact(
        self, page: Page, context: BrowserContext, url: str, query: str
    ) -> Page:
        """
        Handle site-specific interactions (search, login, etc.)
        """
        pass

    def get_hook(self, query: str) -> Callable[..., Awaitable[Page]]:
        """
        Returns a crawl4ai-compatible after_goto hook with query bound
        """

        async def after_goto_hook(
            page: Page,
            context: BrowserContext,
            url: str,
            response: dict,
            **kwargs,
        ) -> Page:
            print(f"[HOOK] Navigated to {url}")
            return await self.interact(page, context, url, query)

        return after_goto_hook

    def get_filename(self, query: str) -> str:
        """Generate safe filename from query"""
        safe_query = "".join(
            c for c in query if c.isalnum() or c in (" ", "-", "_")
        ).rstrip()
        return f"{self.site_name}_{safe_query}"
