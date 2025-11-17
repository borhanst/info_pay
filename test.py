import asyncio
import json

from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy


async def scrape_search_results():
    """
    Complete workflow: Search → Submit → Extract → Paginate
    """
    # Configuration
    SEARCH_TERM = "laptop"
    BASE_URL = "https://example-ecommerce.com"
    MAX_PAGES = 3

    all_products = []

    config = BrowserConfig(
        headless=False,
        verbose=True,
        # slow_mo=50,
        # default_viewport={"width": 1920, "height": 1080},
        # device_scale_factor=1,
    )

    async with AsyncWebCrawler(config=config) as crawler:
        # Step 1: Open initial page
        # print("Opening search page...")
        # initial = await crawler.arun(
        #     url=f"{BASE_URL}/search",
        #     session_id="scrape_session",
        #     cache_mode=CacheMode.BYPASS
        # )

        # if not initial.success:
        #     print(f"Error: {initial.error_message}")
        #     return

        # Step 2: Submit search form
        print(f"Searching for '{SEARCH_TERM}'...")
        search_js = f"""
        document.querySelector('#LastName').value = '{SEARCH_TERM}';
        document.querySelector('#RPNameSubmit').click();
        """

        search_result = await crawler.arun(
            url="https://www.actdatascout.com/RealProperty/Massachusetts/Clinton",
            session_id="scrape_session",
            js_code=search_js,
            wait_for="css:#RealPropertyResultsTable",
            js_only=True,
            cache_mode=CacheMode.BYPASS,
        )

        print("click item")
        search_js = """
        document.querySelector('#RealPropertyResultsTable tbody tr:nth-child(1)').click();
        """

        search_result = await crawler.arun(
            url="https://www.actdatascout.com/RealProperty/Massachusetts/Clinton",
            session_id="scrape_session",
            js_code=search_js,
            wait_for="css:#RealPropertyResultsTable",
            js_only=True,
            cache_mode=CacheMode.BYPASS,
        )

        # Step 3: Define extraction schema
        schema = {
            "name": "Product Results",
            "baseSelector": ".product-card",
            "fields": [
                {"name": "title", "selector": ".product-title", "type": "text"},
                {"name": "price", "selector": ".price", "type": "text"},
                {"name": "rating", "selector": ".rating", "type": "text"},
                {
                    "name": "product_url",
                    "selector": "a.product-link",
                    "type": "attribute",
                    "attribute": "href",
                },
            ],
        }

        extraction_strategy = JsonCssExtractionStrategy(schema)

        # Step 4: Loop through pages
        page_num = 1
        while page_num <= MAX_PAGES:
            print(f"Extracting page {page_num}...")

            # Extract data from current page
            result = await crawler.arun(
                url=search_result.url,
                session_id="scrape_session",
                extraction_strategy=extraction_strategy,
                cache_mode=CacheMode.BYPASS,
            )

            if result.success and result.extracted_content:
                products = json.loads(result.extracted_content)
                all_products.extend(products)
                print(f"  Found {len(products)} products")

            # Check for next page
            if page_num < MAX_PAGES:
                next_js = """
                const nextBtn = document.querySelector('a.next-page');
                if (nextBtn && !nextBtn.classList.contains('disabled')) {
                    nextBtn.click();
                    return true;
                }
                return false;
                """

                # Click next and wait for new content
                paginate = await crawler.arun(
                    url=search_result.url,
                    session_id="scrape_session",
                    js_code=next_js,
                    wait_for="css:.product-grid",
                    js_only=True,
                    cache_mode=CacheMode.BYPASS,
                )

                # If navigation failed or no more pages, break
                if not paginate.success or not paginate.extracted_content:
                    print("No more pages available")
                    break

            page_num += 1

        print(f"\nTotal products extracted: {len(all_products)}")
        return all_products


# Run the scraper
if __name__ == "__main__":
    data = asyncio.run(scrape_search_results())
    # Save results
    with open("scraped_data.json", "w") as f:
        json.dump(data, f, indent=2)


data = [
    [
        {
            "title": "Clinton Town Report",
            "as_of": "As of: 11/13/2025",
            "meta_right": "MBLU 1/ 535/ /PID: 2",
            "property_owner": {
                "name": "AUBUCHON REALTY CO",
                "mailing_address": "73 JUNCTION SQUARE DRIVECONCORD, MA 01742",
                "parcel_use": "Hardware Store",
            },
            "property_information": {
                "physical_address": "26 - 38HIGH ST",
                "map_block_lot_unit": "1/535//",
                "size_acres": "0.39",
            },
            "current_assessment": [
                {
                    "year": "2025",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                }
            ],
            "land_rows": [
                {
                    "land_use": "Hardware Store",
                    "zone": "RB",
                    "use_code": "3210",
                    "size": "16,918",
                    "units": "Square Feet",
                }
            ],
            "deed_transfers": [
                {
                    "deed_date": "2/6/1986",
                    "book": "9220",
                    "page": "0166",
                    "validity_code": "N/A",
                    "est_sale": "$180,000",
                    "owner": "AUBUCHON REALTY CO",
                },
                {
                    "deed_date": "11/29/1973",
                    "book": "5407",
                    "page": "0440",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "SANDLER RALTY TRUST",
                },
                {
                    "deed_date": "N/A",
                    "book": "0000",
                    "page": "0000",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "FISHER SHIRLEY",
                },
            ],
            "commercial_buildings": [
                {
                    "details_title": "Details for Commercial Building 1",
                    "year_built": "1930",
                    "finished_area": "11,138",
                }
            ],
            "outbuildings": [
                {
                    "code": "PAV1",
                    "description": "PAVING-ASPHALT",
                    "size": "6000.00 S.F.",
                    "assessed_value": "$7,200",
                }
            ],
            "assessment_history": [
                {
                    "year": "2024",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                },
                {
                    "year": "2023",
                    "land": "$136,700",
                    "improvements": "$561,700",
                    "total": "$698,400",
                },
                {
                    "year": "2022",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2021",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2020",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
            ],
            "map": {},
        }
    ],
    [
        {
            "title": "Clinton Town Report",
            "as_of": "As of: 11/13/2025",
            "meta_right": "MBLU 1/ 535/ /PID: 2",
            "property_owner": {
                "name": "AUBUCHON REALTY CO",
                "mailing_address": "73 JUNCTION SQUARE DRIVECONCORD, MA 01742",
                "parcel_use": "Hardware Store",
            },
            "property_information": {
                "physical_address": "26 - 38HIGH ST",
                "map_block_lot_unit": "1/535//",
                "size_acres": "0.39",
            },
            "current_assessment": [
                {
                    "year": "2025",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                }
            ],
            "land_rows": [
                {
                    "land_use": "Hardware Store",
                    "zone": "RB",
                    "use_code": "3210",
                    "size": "16,918",
                    "units": "Square Feet",
                }
            ],
            "deed_transfers": [
                {
                    "deed_date": "2/6/1986",
                    "book": "9220",
                    "page": "0166",
                    "validity_code": "N/A",
                    "est_sale": "$180,000",
                    "owner": "AUBUCHON REALTY CO",
                },
                {
                    "deed_date": "11/29/1973",
                    "book": "5407",
                    "page": "0440",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "SANDLER RALTY TRUST",
                },
                {
                    "deed_date": "N/A",
                    "book": "0000",
                    "page": "0000",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "FISHER SHIRLEY",
                },
            ],
            "commercial_buildings": [
                {
                    "details_title": "Details for Commercial Building 1",
                    "year_built": "1930",
                    "finished_area": "11,138",
                }
            ],
            "outbuildings": [
                {
                    "code": "PAV1",
                    "description": "PAVING-ASPHALT",
                    "size": "6000.00 S.F.",
                    "assessed_value": "$7,200",
                }
            ],
            "assessment_history": [
                {
                    "year": "2024",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                },
                {
                    "year": "2023",
                    "land": "$136,700",
                    "improvements": "$561,700",
                    "total": "$698,400",
                },
                {
                    "year": "2022",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2021",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2020",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
            ],
            "map": {},
        }
    ],
    [
        {
            "title": "Clinton Town Report",
            "as_of": "As of: 11/13/2025",
            "meta_right": "MBLU 1/ 535/ /PID: 2",
            "property_owner": {
                "name": "AUBUCHON REALTY CO",
                "mailing_address": "73 JUNCTION SQUARE DRIVECONCORD, MA 01742",
                "parcel_use": "Hardware Store",
            },
            "property_information": {
                "physical_address": "26 - 38HIGH ST",
                "map_block_lot_unit": "1/535//",
                "size_acres": "0.39",
            },
            "current_assessment": [
                {
                    "year": "2025",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                }
            ],
            "land_rows": [
                {
                    "land_use": "Hardware Store",
                    "zone": "RB",
                    "use_code": "3210",
                    "size": "16,918",
                    "units": "Square Feet",
                }
            ],
            "deed_transfers": [
                {
                    "deed_date": "2/6/1986",
                    "book": "9220",
                    "page": "0166",
                    "validity_code": "N/A",
                    "est_sale": "$180,000",
                    "owner": "AUBUCHON REALTY CO",
                },
                {
                    "deed_date": "11/29/1973",
                    "book": "5407",
                    "page": "0440",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "SANDLER RALTY TRUST",
                },
                {
                    "deed_date": "N/A",
                    "book": "0000",
                    "page": "0000",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "FISHER SHIRLEY",
                },
            ],
            "commercial_buildings": [
                {
                    "details_title": "Details for Commercial Building 1",
                    "year_built": "1930",
                    "finished_area": "11,138",
                }
            ],
            "outbuildings": [
                {
                    "code": "PAV1",
                    "description": "PAVING-ASPHALT",
                    "size": "6000.00 S.F.",
                    "assessed_value": "$7,200",
                }
            ],
            "assessment_history": [
                {
                    "year": "2024",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                },
                {
                    "year": "2023",
                    "land": "$136,700",
                    "improvements": "$561,700",
                    "total": "$698,400",
                },
                {
                    "year": "2022",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2021",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2020",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
            ],
            "map": {},
        }
    ],
    [
        {
            "title": "Clinton Town Report",
            "as_of": "As of: 11/13/2025",
            "meta_right": "MBLU 1/ 535/ /PID: 2",
            "property_owner": {
                "name": "AUBUCHON REALTY CO",
                "mailing_address": "73 JUNCTION SQUARE DRIVECONCORD, MA 01742",
                "parcel_use": "Hardware Store",
            },
            "property_information": {
                "physical_address": "26 - 38HIGH ST",
                "map_block_lot_unit": "1/535//",
                "size_acres": "0.39",
            },
            "current_assessment": [
                {
                    "year": "2025",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                }
            ],
            "land_rows": [
                {
                    "land_use": "Hardware Store",
                    "zone": "RB",
                    "use_code": "3210",
                    "size": "16,918",
                    "units": "Square Feet",
                }
            ],
            "deed_transfers": [
                {
                    "deed_date": "2/6/1986",
                    "book": "9220",
                    "page": "0166",
                    "validity_code": "N/A",
                    "est_sale": "$180,000",
                    "owner": "AUBUCHON REALTY CO",
                },
                {
                    "deed_date": "11/29/1973",
                    "book": "5407",
                    "page": "0440",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "SANDLER RALTY TRUST",
                },
                {
                    "deed_date": "N/A",
                    "book": "0000",
                    "page": "0000",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "FISHER SHIRLEY",
                },
            ],
            "commercial_buildings": [
                {
                    "details_title": "Details for Commercial Building 1",
                    "year_built": "1930",
                    "finished_area": "11,138",
                }
            ],
            "outbuildings": [
                {
                    "code": "PAV1",
                    "description": "PAVING-ASPHALT",
                    "size": "6000.00 S.F.",
                    "assessed_value": "$7,200",
                }
            ],
            "assessment_history": [
                {
                    "year": "2024",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                },
                {
                    "year": "2023",
                    "land": "$136,700",
                    "improvements": "$561,700",
                    "total": "$698,400",
                },
                {
                    "year": "2022",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2021",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2020",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
            ],
            "map": {},
        }
    ],
    [
        {
            "title": "Clinton Town Report",
            "as_of": "As of: 11/13/2025",
            "meta_right": "MBLU 1/ 535/ /PID: 2",
            "property_owner": {
                "name": "AUBUCHON REALTY CO",
                "mailing_address": "73 JUNCTION SQUARE DRIVECONCORD, MA 01742",
                "parcel_use": "Hardware Store",
            },
            "property_information": {
                "physical_address": "26 - 38HIGH ST",
                "map_block_lot_unit": "1/535//",
                "size_acres": "0.39",
            },
            "current_assessment": [
                {
                    "year": "2025",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                }
            ],
            "land_rows": [
                {
                    "land_use": "Hardware Store",
                    "zone": "RB",
                    "use_code": "3210",
                    "size": "16,918",
                    "units": "Square Feet",
                }
            ],
            "deed_transfers": [
                {
                    "deed_date": "2/6/1986",
                    "book": "9220",
                    "page": "0166",
                    "validity_code": "N/A",
                    "est_sale": "$180,000",
                    "owner": "AUBUCHON REALTY CO",
                },
                {
                    "deed_date": "11/29/1973",
                    "book": "5407",
                    "page": "0440",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "SANDLER RALTY TRUST",
                },
                {
                    "deed_date": "N/A",
                    "book": "0000",
                    "page": "0000",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "FISHER SHIRLEY",
                },
            ],
            "commercial_buildings": [
                {
                    "details_title": "Details for Commercial Building 1",
                    "year_built": "1930",
                    "finished_area": "11,138",
                }
            ],
            "outbuildings": [
                {
                    "code": "PAV1",
                    "description": "PAVING-ASPHALT",
                    "size": "6000.00 S.F.",
                    "assessed_value": "$7,200",
                }
            ],
            "assessment_history": [
                {
                    "year": "2024",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                },
                {
                    "year": "2023",
                    "land": "$136,700",
                    "improvements": "$561,700",
                    "total": "$698,400",
                },
                {
                    "year": "2022",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2021",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2020",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
            ],
            "map": {},
        }
    ],
    [
        {
            "title": "Clinton Town Report",
            "as_of": "As of: 11/13/2025",
            "meta_right": "MBLU 1/ 535/ /PID: 2",
            "property_owner": {
                "name": "AUBUCHON REALTY CO",
                "mailing_address": "73 JUNCTION SQUARE DRIVECONCORD, MA 01742",
                "parcel_use": "Hardware Store",
            },
            "property_information": {
                "physical_address": "26 - 38HIGH ST",
                "map_block_lot_unit": "1/535//",
                "size_acres": "0.39",
            },
            "current_assessment": [
                {
                    "year": "2025",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                }
            ],
            "land_rows": [
                {
                    "land_use": "Hardware Store",
                    "zone": "RB",
                    "use_code": "3210",
                    "size": "16,918",
                    "units": "Square Feet",
                }
            ],
            "deed_transfers": [
                {
                    "deed_date": "2/6/1986",
                    "book": "9220",
                    "page": "0166",
                    "validity_code": "N/A",
                    "est_sale": "$180,000",
                    "owner": "AUBUCHON REALTY CO",
                },
                {
                    "deed_date": "11/29/1973",
                    "book": "5407",
                    "page": "0440",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "SANDLER RALTY TRUST",
                },
                {
                    "deed_date": "N/A",
                    "book": "0000",
                    "page": "0000",
                    "validity_code": "N/A",
                    "est_sale": "$0",
                    "owner": "FISHER SHIRLEY",
                },
            ],
            "commercial_buildings": [
                {
                    "details_title": "Details for Commercial Building 1",
                    "year_built": "1930",
                    "finished_area": "11,138",
                }
            ],
            "outbuildings": [
                {
                    "code": "PAV1",
                    "description": "PAVING-ASPHALT",
                    "size": "6000.00 S.F.",
                    "assessed_value": "$7,200",
                }
            ],
            "assessment_history": [
                {
                    "year": "2024",
                    "land": "$136,300",
                    "improvements": "$576,800",
                    "total": "$713,100",
                },
                {
                    "year": "2023",
                    "land": "$136,700",
                    "improvements": "$561,700",
                    "total": "$698,400",
                },
                {
                    "year": "2022",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2021",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
                {
                    "year": "2020",
                    "land": "$124,200",
                    "improvements": "$561,700",
                    "total": "$685,900",
                },
            ],
            "map": {},
        }
    ],
]
