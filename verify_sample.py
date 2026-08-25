"""Dependency-free verification of the seeded SQLite data and allocation logic."""
import json
import sqlite3
from decimal import Decimal
from pathlib import Path

from inventory.services import allocate_materials

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "db.sqlite3"


def fetch_data():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    products = [dict(r) for r in conn.execute(
        "SELECT id, product_name, product_code FROM products ORDER BY id"
    )]

    relations = []
    for row in conn.execute(
        """
        SELECT pm.id, pm.product_id, pm.material_id, m.material_name, pm.quantity
        FROM product_materials pm
        JOIN materials m ON m.id = pm.material_id
        ORDER BY pm.id
        """
    ):
        item = dict(row)
        item["quantity"] = Decimal(str(item["quantity"]))
        relations.append(item)

    warehouses = []
    for row in conn.execute(
        "SELECT id, material_id, remainder, price FROM warehouses ORDER BY id"
    ):
        item = dict(row)
        item["remainder"] = Decimal(str(item["remainder"]))
        item["price"] = Decimal(str(item["price"]))
        warehouses.append(item)

    conn.close()
    return products, relations, warehouses


def main():
    request_data = json.loads((BASE_DIR / "sample_request.json").read_text())
    expected = json.loads((BASE_DIR / "sample_response.json").read_text())
    products, relations, warehouses = fetch_data()
    before = [dict(item) for item in warehouses]

    actual = allocate_materials(request_data, products, relations, warehouses)
    assert actual == expected, f"Unexpected response:\n{json.dumps(actual, indent=2)}"
    assert warehouses == before, "In-memory source warehouse data was modified."

    # Verify database remainders did not change.
    _, _, after_warehouses = fetch_data()
    assert after_warehouses == before, "Database warehouse remainder changed."
    print("OK: sample response matches exactly and warehouse remainder is unchanged.")


if __name__ == "__main__":
    main()
