import asyncio

from crawl4ai.async_configs import BrowserConfig

from services.crawler_services import ActDataScoutCrawlerService, BaseCrawlerService, CrawlError
from services.strategy_factory import StrategyFactory
from utils.exporter import DataExporter


async def run_extraction(
    site_name: str,
    query: str,
    data_source: str = "schema",
    headless: bool = False,
) -> None:
    """
    Run complete extraction pipeline for a given site and query

    Args:
        site_name: Registered site name
        query: Search query
        headless: Run browser in headless mode
    """
    try:
        # Get strategy
        strategy = StrategyFactory.get_strategy(site_name)


        # Extract data
        service = ActDataScoutCrawlerService(data_source=data_source)
        data = await service.extract(
            url=strategy.base_url, query=query, strategy=strategy
        )

        # Export results
        filename = strategy.get_filename(query)
        DataExporter.export(data, filename, formats=["json"], output_dir=f"data/{site_name}")

        print(f"\n✅ Success! Extracted {len(data)} records from {site_name}")

    except CrawlError as e:
        print(f"\n❌ Crawl error: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")


async def interactive_main():
    """Interactive command-line interface"""
    print("=== Multi-Site Web Scraper ===\n")

    # Show available sites
    sites = StrategyFactory.list_sites()
    for i, val in enumerate(sites):
        print(f"{i}. {val}")
    # print(f"Available sites: {', '.join(sites)}\n")

    # Get user input
    site_id = int(input("Enter site name: ").strip())
    query = input("Enter search query: ").strip()
    data_source = input("Enter data source (table/schema): ").strip().lower()
    if not data_source:
        data_source = "schema"
    site_name = sites[site_id]
    if not site_name or not query:
        print("Error: Both site name and query are required")
        return

    await run_extraction(
        site_name, query, data_source=data_source, headless=False
    )


if __name__ == "__main__":
    asyncio.run(interactive_main())
