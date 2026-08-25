from collections import defaultdict
from copy import deepcopy
from decimal import Decimal


def _api_number(value: Decimal):
    """Return integers without .0, otherwise a normal JSON float."""
    value = Decimal(value)
    if value == value.to_integral_value():
        return int(value)
    return float(value.normalize())


def allocate_materials(requested_products, products, product_materials, warehouses):
    """
    Pure allocation function.

    Database rows are represented by dictionaries. Warehouse remainder is copied
    to an in-memory map and never written back to the database.

    Allocation order:
      1. request product order;
      2. product-material relation order;
      3. warehouse batch id (FIFO by id).
    """
    products_by_code = {int(row["product_code"]): row for row in products}

    materials_by_product = defaultdict(list)
    for row in product_materials:
        materials_by_product[row["product_id"]].append(row)
    for rows in materials_by_product.values():
        rows.sort(key=lambda item: item["id"])

    warehouses_by_material = defaultdict(list)
    for row in warehouses:
        warehouses_by_material[row["material_id"]].append(row)
    for rows in warehouses_by_material.values():
        rows.sort(key=lambda item: item["id"])

    virtual_remainders = {
        row["id"]: Decimal(row["remainder"])
        for row in deepcopy(warehouses)
    }

    result = []

    for request_item in requested_products:
        product_code = int(request_item["product_code"])
        product_qty = int(request_item["quantity"])
        product = products_by_code[product_code]
        allocations = []

        for relation in materials_by_product[product["id"]]:
            required_qty = Decimal(relation["quantity"]) * product_qty
            missing_qty = required_qty
            material_name = relation["material_name"]

            for batch in warehouses_by_material.get(relation["material_id"], []):
                available = virtual_remainders[batch["id"]]
                if available <= 0 or missing_qty <= 0:
                    continue

                take_qty = min(available, missing_qty)
                virtual_remainders[batch["id"]] -= take_qty
                missing_qty -= take_qty

                allocations.append(
                    {
                        "warehouse_id": batch["id"],
                        "material_name": material_name,
                        "qty": _api_number(take_qty),
                        "price": _api_number(Decimal(batch["price"])),
                    }
                )

            if missing_qty > 0:
                allocations.append(
                    {
                        "warehouse_id": None,
                        "material_name": material_name,
                        "qty": _api_number(missing_qty),
                        "price": None,
                    }
                )

        result.append(
            {
                "product_name": product["product_name"],
                "product_qty": product_qty,
                "product_materials": allocations,
            }
        )

    return {"result": result}
