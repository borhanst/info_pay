import json
from pathlib import Path
from typing import List

import pandas as pd
from pydantic import BaseModel


class DataExporter:
    """Handles export of nested Pydantic models"""

    @staticmethod
    def export(
        data: List[BaseModel],
        base_filename: str,
        formats: List[str] = None,
        output_dir: str = "data",
    ) -> None:
        """
        Export Pydantic models to CSV/JSON with nested structure

        Args:
            data: List of Pydantic model instances
            base_filename: Base filename without extension
            formats: List of formats ('csv', 'json')
            output_dir: Output directory
        """
        formats = formats or ["csv", "json"]

        if not data:
            print("No data to export")
            return

        Path(output_dir).mkdir(exist_ok=True)
        filepath = Path(output_dir) / base_filename

        # Convert to list of dicts (handles nested models automatically)
        dict_data = [item.model_dump(by_alias=True) for item in data]

        if "csv" in formats:
            csv_path = filepath.with_suffix(".csv")
            # Flatten nested structure for CSV
            df = pd.json_normalize(dict_data, sep="_")
            df.to_csv(csv_path, index=False)
            print(f"✓ Exported CSV (flattened): {csv_path}")

        if "json" in formats:
            json_path = filepath.with_suffix(".json")
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(dict_data, f, indent=2, ensure_ascii=False)
            print(f"✓ Exported JSON (nested): {json_path}")
