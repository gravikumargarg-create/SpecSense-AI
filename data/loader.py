"""
Load and validate product catalog from CSV.
"""
import csv
from pathlib import Path

import pandas as pd

from models import Product


def load_products_csv(path: Path) -> list[Product]:
    """Load products from CSV; convert to Pydantic Product list."""
    df = pd.read_csv(path)
    products = []
    for _, row in df.iterrows():
        specs = {}
        for col in df.columns:
            if col not in ("id", "name", "category", "description", "price"):
                val = row.get(col)
                if pd.notna(val) and str(val).strip():
                    try:
                        specs[col] = float(val) if "." in str(val) or str(val).isdigit() else str(val)
                    except ValueError:
                        specs[col] = str(val)
        products.append(
            Product(
                id=str(row["id"]),
                name=str(row["name"]),
                category=str(row["category"]),
                description=str(row.get("description", "")),
                price=float(row.get("price", 0)),
                specs=specs,
            )
        )
    return products
