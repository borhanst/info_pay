from enum import StrEnum


class DataSource(StrEnum):
    SCHEMA = "schema"
    TABLE = "table"



class CrawlError(Exception):
    """Custom exception for crawl failures"""

    pass