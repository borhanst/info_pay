import json
from abc import ABC, abstractmethod
from typing import Any, Dict, List

from crawl4ai import CrawlResult

from utils.constant import DataSource


class BaseDataConverter(ABC):
    """Abstract converter for different data sources"""

    @property
    @abstractmethod
    def source_type(self) -> DataSource:
        pass

    @abstractmethod
    def convert(self, result: CrawlResult) -> List[Dict[str, Any]]:
        """Convert CrawlResult to standardized format"""
        pass


class ConverterFactory:
    """Factory to manage and retrieve converters"""

    _converters: Dict[DataSource, BaseDataConverter] = {}

    @classmethod
    def register(cls, converter: BaseDataConverter):
        """Register a converter instance"""
        cls._converters[converter.source_type] = converter

    @classmethod
    def get_converter(cls, source: DataSource) -> BaseDataConverter:
        """Get converter for a data source"""
        if source not in cls._converters:
            raise ValueError(f"No converter registered for {source.value}")
        return cls._converters[source]

    @classmethod
    def convert(
        cls, source: DataSource, result: CrawlResult
    ) -> List[Dict[str, Any]]:
        """Shortcut: convert result using appropriate converter"""
        converter = cls.get_converter(source)
        return converter.convert(result)


def register_converter(cls):
    """Decorator to register a converter class"""
    ConverterFactory.register(cls())
    return cls


@register_converter
class SchemaConverter(BaseDataConverter):
    """Converts JSON CSS extraction results"""

    @property
    def source_type(self) -> DataSource:
        return DataSource.SCHEMA

    def convert(self, result: CrawlResult) -> List[Dict[str, Any]]:
        if isinstance(result, list):
            return result
        if not result.extracted_content:
            return []
        return json.loads(result.extracted_content)


@register_converter
class TableConverter(BaseDataConverter):
    """Converts HTML table data"""

    @property
    def source_type(self) -> DataSource:
        return DataSource.TABLE

    def convert(self, result: CrawlResult) -> List[Dict[str, Any]]:
        if not result.tables:
            return []

        # Combine all tables into one dataset
        all_rows = []
        for idx, table in enumerate(result.tables):
            headers = table.get("headers", [])
            rows = table.get("rows", [])

            # Add table ID to each row for tracking
            for row in rows:
                row_dict = dict(zip(headers, row))
                row_dict["_table_id"] = idx
                row_dict["_table_source"] = table.get("metadata", {}).get(
                    "source"
                )
                all_rows.append(row_dict)

        return all_rows


class MarkupConverter(BaseDataConverter):
    """Extracts raw HTML/markup content"""

    @property
    def source_type(self) -> DataSource:
        return DataSource.MARKUP

    def convert(self, result: CrawlResult) -> List[Dict[str, Any]]:
        return [
            {
                "url": result.url,
                "status_code": result.status_code,
                "html": result.html,
                "cleaned_html": result.cleaned_html,
                "markdown": result.markdown,
            }
        ]


class LinksConverter(BaseDataConverter):
    """Extracts all hyperlinks"""

    @property
    def source_type(self) -> DataSource:
        return DataSource.LINKS

    def convert(self, result: CrawlResult) -> List[Dict[str, Any]]:
        if not result.links:
            return []

        return [
            {
                "text": link.get("text"),
                "href": link.get("href"),
                "target": link.get("target"),
                "rel": link.get("rel"),
            }
            for link in result.links.get("internal", [])
            + result.links.get("external", [])
        ]


class ScreenshotConverter(BaseDataConverter):
    """Converts screenshot data (returns metadata, not bytes)"""

    @property
    def source_type(self) -> DataSource:
        return DataSource.SCREENSHOT

    def convert(self, result: CrawlResult) -> List[Dict[str, Any]]:
        if not result.screenshot:
            return []

        return [
            {
                "url": result.url,
                "screenshot_size": len(result.screenshot)
                if result.screenshot
                else 0,
                "format": "png",
                # Note: actual bytes would be saved separately, not in DataFrame
            }
        ]
