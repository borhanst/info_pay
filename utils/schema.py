ACT_DATA_SCOUT = {
    "name": "ClintonTownParcelSchema",
    "baseSelector": "div#printArea",
    "fields": [
        {
            "name": "rawHeader",
            "type": "text",
            "selector": "div.marginTop20 span.pull-right",
        },
        {
            "name": "ownerInfo",
            "type": "nested",
            "selector": "div.panel:has(div.panel-heading:contains('Property Owner'))",
            "fields": [
                {
                    "name": "ownerName",
                    "type": "text",
                    "selector": "tr:nth-child(1) td:nth-child(2)",
                },
                {
                    "name": "parcelType",
                    "type": "text",
                    "selector": "tr:nth-child(3) td:nth-child(2)",
                },
                {
                    "name": "fullAddress",
                    "type": "text",
                    "selector": "tr:nth-child(2) td:nth-child(2)",
                    "transform": "normalize_space",
                },
            ],
        },
        {
            "name": "parcelInfo",
            "type": "nested",
            "selector": "div.panel:has(div.panel-heading:contains('Property Information'))",
            "fields": [
                {
                    "name": "location",
                    "type": "text",
                    "selector": "tr:nth-child(1) td:nth-child(2)",
                    "transform": "normalize_address",
                },
                {
                    "name": "mapId",
                    "type": "text",
                    "selector": "tr:nth-child(2) td:nth-child(2)",
                },
                {
                    "name": "lotSize",
                    "type": "text",
                    "selector": "tr:nth-child(3) td:nth-child(2)",
                },
                # {
                #     "name": "mapId",
                #     "selector": "td:contains('Map/Block/Lot/Unit:') + td",
                #     "type": "text",
                #     "transform": "split_by_slash_and_get_first",
                # },
            ],
        },
        {
            "name": "currentValue",
            "type": "nested",
            "selector": "div.panel:has(div.panel-heading:contains('Current Assessment')) table tbody tr",
            "fields": [
                {"name": "year", "type": "text", "selector": "td:nth-child(1)"},
                {
                    "name": "land",
                    "type": "text",
                    "selector": "td:nth-child(2)",
                    "transform": "clean_currency",
                },
                {
                    "name": "improvements",
                    "type": "text",
                    "selector": "td:nth-child(3)",
                    "transform": "clean_currency",
                },
                {
                    "name": "total",
                    "type": "text",
                    "selector": "td:nth-child(4)",
                    "transform": "clean_currency",
                },
            ],
        },
        {
            "name": "landDescription",
            "type": "list",
            "selector": "div.panel:has(div.panel-heading:contains('Land')) table tbody tr:not(:last-child)",
            "fields": [
                {
                    "name": "landType",
                    "type": "text",
                    "selector": "td:nth-child(1)",
                },
                {
                    "name": "zoning",
                    "type": "text",
                    "selector": "td:nth-child(2)",
                },
                {"name": "code", "type": "text", "selector": "td:nth-child(3)"},
                {
                    "name": "size",
                    "type": "text",
                    "selector": "td:nth-child(4)",
                    "transform": "clean_number",
                },
                {
                    "name": "units",
                    "type": "text",
                    "selector": "td:nth-child(5)",
                },
            ],
        },
        {
            "name": "salesInfo",
            "type": "list",
            "selector": "div.panel:has(div.panel-heading:contains('Deed Transfers')) table tbody tr",
            "fields": [
                {
                    "name": "saleDate",
                    "type": "text",
                    "selector": "td:nth-child(1)",
                },
                {"name": "book", "type": "text", "selector": "td:nth-child(2)"},
                {"name": "page", "type": "text", "selector": "td:nth-child(3)"},
                {
                    "name": "validCode",
                    "type": "text",
                    "selector": "td:nth-child(4)",
                },
                {
                    "name": "salePrice",
                    "type": "text",
                    "selector": "td:nth-child(5)",
                    "transform": "clean_currency",
                },
                {
                    "name": "buyerName",
                    "type": "text",
                    "selector": "td:nth-child(6)",
                },
            ],
        },
        {
            "name": "pictures",
            "type": "list",
            "selector": "div.photo-sketch-wrapper",
            "fields": [
                {
                    "name": "picture",
                    "type": "attribute",
                    "selector": "img[alt='Photo']",
                    "attribute": "src",
                },
                {
                    "name": "pictureType",
                    "type": "attribute",
                    "selector": "img[alt='Photo']",
                    "attribute": "alt",
                },
            ],
        },
        {
            "name": "buildingDetails",
            "type": "nested",
            "selector": "div#commercialCardsSection",
            "fields": [
                {
                    "name": "builtYear",
                    "type": "text",
                    "selector": "div.panel:has(div.panel-heading:contains('Details for Commercial Building')) table tbody tr:nth-child(2) td:nth-child(1)",
                },
                {
                    "name": "totalLivingArea",
                    "type": "text",
                    "selector": "div.panel:has(div.panel-heading:contains('Details for Commercial Building')) table tbody tr:nth-child(2) td:nth-child(2)",
                    "transform": "clean_number",
                },
            ],
        },
        {
            "name": "buildingFeatures",
            "type": "list",
            "selector": "div.panel-residentialSub:has(div.panel-heading:contains('Section 1')) table tbody tr",
            "fields": [
                {
                    "name": "label",
                    "type": "text",
                    "selector": "td:nth-child(1)",
                },
                {
                    "name": "value",
                    "type": "text",
                    "selector": "td:nth-child(2)",
                },
            ],
        },
        {
            "name": "buildingAreas",
            "type": "list",
            "selector": "div.panel-residentialSub:has(div.panel-heading:contains('Building Sub-Areas (sq ft)')) table tbody tr:not(:last-child)",
            "fields": [
                {"name": "code", "type": "text", "selector": "td:nth-child(1)"},
                {
                    "name": "description",
                    "type": "text",
                    "selector": "td:nth-child(2)",
                },
                {
                    "name": "grossArea",
                    "type": "text",
                    "selector": "td:nth-child(3)",
                    "transform": "clean_number",
                },
                {
                    "name": "livingArea",
                    "type": "text",
                    "selector": "td:nth-child(4)",
                    "transform": "clean_number",
                },
            ],
        },
        {
            "name": "extraFeatures",
            "type": "list",
            "selector": "div.panel:has(div.panel-heading:contains('Outbuildings and Yard Improvements')) table tbody tr",
            "fields": [
                {"name": "code", "type": "text", "selector": "td:nth-child(1)"},
                {
                    "name": "description",
                    "type": "text",
                    "selector": "td:nth-child(2)",
                },
                {"name": "size", "type": "text", "selector": "td:nth-child(3)"},
                {
                    "name": "assessedValue",
                    "type": "text",
                    "selector": "td:nth-child(4)",
                    "transform": "clean_currency",
                },
            ],
        },
        {
            "name": "assessmentHistory",
            "type": "list",
            "selector": "div.panel:has(div.panel-heading:contains('Assessment History')) table tbody tr",
            "fields": [
                {
                    "name": "fiscalYear",
                    "type": "text",
                    "selector": "td:nth-child(1)",
                },
                {
                    "name": "landValue",
                    "type": "text",
                    "selector": "td:nth-child(2)",
                    "transform": "clean_currency",
                },
                {
                    "name": "improvements",
                    "type": "text",
                    "selector": "td:nth-child(3)",
                    "transform": "clean_currency",
                },
                {
                    "name": "totalValue",
                    "type": "text",
                    "selector": "td:nth-child(4)",
                    "transform": "clean_currency",
                },
            ],
        },
    ],
}


SCHEMA = {"actdatascout": ACT_DATA_SCOUT}


d1 = [
    {
        "rawHeader": "MBLU 1/ 535/ /PID: 2",
        "ownerInfo": {
            "ownerName": "AUBUCHON REALTY CO",
            "parcelType": "Hardware Store",
            "fullAddress": "73 JUNCTION SQUARE DRIVECONCORD, MA 01742",
        },
        "parcelInfo": {
            "location": "26 - 38HIGH ST",
            "mapId": "1/535//",
            "lotSize": "0.39",
        },
        "currentValue": {
            "year": "2025",
            "land": "$136,300",
            "improvements": "$576,800",
            "total": "$713,100",
        },
        "landDescription": [
            {
                "landType": "Hardware Store",
                "zoning": "RB",
                "code": "3210",
                "size": "16,918",
                "units": "Square Feet",
            }
        ],
        "salesInfo": [
            {
                "saleDate": "2/6/1986",
                "book": "9220",
                "page": "0166",
                "validCode": "N/A",
                "salePrice": "$180,000",
                "buyerName": "AUBUCHON REALTY CO",
            },
            {
                "saleDate": "11/29/1973",
                "book": "5407",
                "page": "0440",
                "validCode": "N/A",
                "salePrice": "$0",
                "buyerName": "SANDLER RALTY TRUST",
            },
            {
                "saleDate": "N/A",
                "book": "0000",
                "page": "0000",
                "validCode": "N/A",
                "salePrice": "$0",
                "buyerName": "FISHER SHIRLEY",
            },
        ],
        "pictures": [
            {
                "picture": "https://img.vgsi.com/images/MA/Clinton/Images/0025/2_2_1_1.JPG?hash=s9tzmtnOxtmQ1sn3t8mHFg&expires=1763389616",
                "pictureType": "Photo",
            }
        ],
        "buildingDetails": {"builtYear": "1930", "totalLivingArea": "11,138"},
        "buildingFeatures": [
            {"label": "Year Built:", "value": "1930"},
            {"label": "Living Area:", "value": "N/A"},
            {"label": "Style:", "value": "Discount Store"},
            {"label": "Model:", "value": "Commercial"},
            {"label": "Stories:", "value": "1"},
            {"label": "Foundation:", "value": "NONE"},
            {"label": "Roof:", "value": "Tar & Gravel"},
            {"label": "Structural Frame:", "value": "N/A"},
            {"label": "Exterior Wall:", "value": "MASONRY"},
            {"label": "Interior Wall:", "value": "Drywall/Sheet"},
            {"label": "Interior Floor:", "value": "Vinyl/Asphalt"},
            {"label": "A/C Type:", "value": "Hot Air-no Duc"},
            {"label": "Heat Fuel 1:", "value": "Gas"},
            {"label": "Heat Fuel 2:", "value": "N/A"},
        ],
        "buildingAreas": [
            {
                "code": "BAS",
                "description": "First Floor",
                "grossArea": "11,138",
                "livingArea": "11,138",
            },
            {
                "code": "CAN",
                "description": "Canopy",
                "grossArea": "260",
                "livingArea": "0",
            },
            {
                "code": "FOP",
                "description": "Porch, Open, Finished",
                "grossArea": "100",
                "livingArea": "0",
            },
            {
                "code": "UBM",
                "description": "Basement, Unfinished",
                "grossArea": "7,538",
                "livingArea": "0",
            },
        ],
        "extraFeatures": [
            {
                "code": "PAV1",
                "description": "PAVING-ASPHALT",
                "size": "6000.00 S.F.",
                "assessedValue": "$7,200",
            }
        ],
        "assessmentHistory": [
            {
                "fiscalYear": "2024",
                "landValue": "$136,300",
                "improvements": "$576,800",
                "totalValue": "$713,100",
            },
            {
                "fiscalYear": "2023",
                "landValue": "$136,700",
                "improvements": "$561,700",
                "totalValue": "$698,400",
            },
            {
                "fiscalYear": "2022",
                "landValue": "$124,200",
                "improvements": "$561,700",
                "totalValue": "$685,900",
            },
            {
                "fiscalYear": "2021",
                "landValue": "$124,200",
                "improvements": "$561,700",
                "totalValue": "$685,900",
            },
            {
                "fiscalYear": "2020",
                "landValue": "$124,200",
                "improvements": "$561,700",
                "totalValue": "$685,900",
            },
        ],
    }
]
