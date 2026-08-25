from copy import deepcopy

from django.test import TestCase
from rest_framework.test import APIClient

from .models import Material, Product, ProductMaterial, Warehouse


class WarehouseCalculateAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        mato = Material.objects.create(material_name="Mato")
        tugma = Material.objects.create(material_name="Tugma")
        ip = Material.objects.create(material_name="Ip")
        zamok = Material.objects.create(material_name="Zamok")

        koylak = Product.objects.create(product_name="Koylak", product_code=238923)
        shim = Product.objects.create(product_name="Shim", product_code=498723)

        ProductMaterial.objects.create(product=koylak, material=mato, quantity="0.8")
        ProductMaterial.objects.create(product=koylak, material=tugma, quantity="5")
        ProductMaterial.objects.create(product=koylak, material=ip, quantity="10")
        ProductMaterial.objects.create(product=shim, material=mato, quantity="1.4")
        ProductMaterial.objects.create(product=shim, material=ip, quantity="15")
        ProductMaterial.objects.create(product=shim, material=zamok, quantity="1")

        Warehouse.objects.create(material=mato, remainder="12", price="1500")
        Warehouse.objects.create(material=mato, remainder="40", price="1600")
        Warehouse.objects.create(material=ip, remainder="40", price="500")
        Warehouse.objects.create(material=ip, remainder="300", price="550")
        Warehouse.objects.create(material=tugma, remainder="150", price="300")
        Warehouse.objects.create(material=zamok, remainder="20", price="2000")

    def setUp(self):
        self.client = APIClient()

    def test_expected_task_response_and_remainders_unchanged(self):
        before = list(Warehouse.objects.order_by("id").values("id", "remainder"))
        response = self.client.post(
            "/api/warehouse/calculate/",
            [
                {"product_code": 238923, "quantity": 30},
                {"product_code": 498723, "quantity": 20},
            ],
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["result"][0]["product_name"], "Koylak")
        self.assertEqual(response.data["result"][1]["product_materials"][1]["qty"], 40)
        self.assertEqual(response.data["result"][1]["product_materials"][2]["warehouse_id"], None)
        self.assertEqual(response.data["result"][1]["product_materials"][2]["qty"], 260)

        after = list(Warehouse.objects.order_by("id").values("id", "remainder"))
        self.assertEqual(before, after)

    def test_accepts_single_object(self):
        response = self.client.post(
            "/api/warehouse/calculate/",
            {"product_code": 238923, "quantity": 10},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["result"]), 1)

    def test_unknown_product_returns_404(self):
        response = self.client.post(
            "/api/warehouse/calculate/",
            {"product_code": 999999, "quantity": 1},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_invalid_quantity_returns_400(self):
        response = self.client.post(
            "/api/warehouse/calculate/",
            {"product_code": 238923, "quantity": 0},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
