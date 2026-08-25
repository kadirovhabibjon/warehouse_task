import copy
import unittest
from decimal import Decimal

from inventory.services import allocate_materials


class AllocationServiceTests(unittest.TestCase):
    def setUp(self):
        self.products = [
            {"id": 1, "product_name": "Koylak", "product_code": 238923},
            {"id": 2, "product_name": "Shim", "product_code": 498723},
        ]
        self.product_materials = [
            {"id": 1, "product_id": 1, "material_id": 1, "material_name": "Mato", "quantity": Decimal("0.8")},
            {"id": 2, "product_id": 1, "material_id": 2, "material_name": "Tugma", "quantity": Decimal("5")},
            {"id": 3, "product_id": 1, "material_id": 3, "material_name": "Ip", "quantity": Decimal("10")},
            {"id": 4, "product_id": 2, "material_id": 1, "material_name": "Mato", "quantity": Decimal("1.4")},
            {"id": 5, "product_id": 2, "material_id": 3, "material_name": "Ip", "quantity": Decimal("15")},
            {"id": 6, "product_id": 2, "material_id": 4, "material_name": "Zamok", "quantity": Decimal("1")},
        ]
        self.warehouses = [
            {"id": 1, "material_id": 1, "remainder": Decimal("12"), "price": Decimal("1500")},
            {"id": 2, "material_id": 1, "remainder": Decimal("40"), "price": Decimal("1600")},
            {"id": 3, "material_id": 3, "remainder": Decimal("40"), "price": Decimal("500")},
            {"id": 4, "material_id": 3, "remainder": Decimal("300"), "price": Decimal("550")},
            {"id": 5, "material_id": 2, "remainder": Decimal("150"), "price": Decimal("300")},
            {"id": 6, "material_id": 4, "remainder": Decimal("20"), "price": Decimal("2000")},
        ]

    def test_task_expected_response_and_no_mutation(self):
        original = copy.deepcopy(self.warehouses)
        payload = [
            {"product_code": 238923, "quantity": 30},
            {"product_code": 498723, "quantity": 20},
        ]

        response = allocate_materials(
            payload,
            self.products,
            self.product_materials,
            self.warehouses,
        )

        self.assertEqual(self.warehouses, original)
        self.assertEqual(
            response,
            {
                "result": [
                    {
                        "product_name": "Koylak",
                        "product_qty": 30,
                        "product_materials": [
                            {"warehouse_id": 1, "material_name": "Mato", "qty": 12, "price": 1500},
                            {"warehouse_id": 2, "material_name": "Mato", "qty": 12, "price": 1600},
                            {"warehouse_id": 5, "material_name": "Tugma", "qty": 150, "price": 300},
                            {"warehouse_id": 3, "material_name": "Ip", "qty": 40, "price": 500},
                            {"warehouse_id": 4, "material_name": "Ip", "qty": 260, "price": 550},
                        ],
                    },
                    {
                        "product_name": "Shim",
                        "product_qty": 20,
                        "product_materials": [
                            {"warehouse_id": 2, "material_name": "Mato", "qty": 28, "price": 1600},
                            {"warehouse_id": 4, "material_name": "Ip", "qty": 40, "price": 550},
                            {"warehouse_id": None, "material_name": "Ip", "qty": 260, "price": None},
                            {"warehouse_id": 6, "material_name": "Zamok", "qty": 20, "price": 2000},
                        ],
                    },
                ]
            },
        )

    def test_single_product_allocation(self):
        response = allocate_materials(
            [{"product_code": 238923, "quantity": 10}],
            self.products,
            self.product_materials,
            self.warehouses,
        )
        first = response["result"][0]
        self.assertEqual(first["product_name"], "Koylak")
        self.assertEqual(first["product_qty"], 10)
        self.assertEqual(first["product_materials"][0]["qty"], 8)


if __name__ == "__main__":
    unittest.main()
