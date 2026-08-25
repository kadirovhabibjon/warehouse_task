from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from inventory.models import Material, Product, ProductMaterial, Warehouse


class Command(BaseCommand):
    help = "Load the exact mock-task sample data into SQLite."

    @transaction.atomic
    def handle(self, *args, **options):
        ProductMaterial.objects.all().delete()
        Warehouse.objects.all().delete()
        Product.objects.all().delete()
        Material.objects.all().delete()

        mato = Material.objects.create(id=1, material_name="Mato")
        tugma = Material.objects.create(id=2, material_name="Tugma")
        ip = Material.objects.create(id=3, material_name="Ip")
        zamok = Material.objects.create(id=4, material_name="Zamok")

        koylak = Product.objects.create(id=1, product_name="Koylak", product_code=238923)
        shim = Product.objects.create(id=2, product_name="Shim", product_code=498723)

        ProductMaterial.objects.bulk_create(
            [
                ProductMaterial(id=1, product=koylak, material=mato, quantity=Decimal("0.8")),
                ProductMaterial(id=2, product=koylak, material=tugma, quantity=Decimal("5")),
                ProductMaterial(id=3, product=koylak, material=ip, quantity=Decimal("10")),
                ProductMaterial(id=4, product=shim, material=mato, quantity=Decimal("1.4")),
                # The task's expected response requires 300 units for 20 Shim => 15 per Shim.
                ProductMaterial(id=5, product=shim, material=ip, quantity=Decimal("15")),
                ProductMaterial(id=6, product=shim, material=zamok, quantity=Decimal("1")),
            ]
        )

        Warehouse.objects.bulk_create(
            [
                Warehouse(id=1, material=mato, remainder=Decimal("12"), price=Decimal("1500")),
                Warehouse(id=2, material=mato, remainder=Decimal("40"), price=Decimal("1600")),
                Warehouse(id=3, material=ip, remainder=Decimal("40"), price=Decimal("500")),
                Warehouse(id=4, material=ip, remainder=Decimal("300"), price=Decimal("550")),
                Warehouse(id=5, material=tugma, remainder=Decimal("150"), price=Decimal("300")),
                Warehouse(id=6, material=zamok, remainder=Decimal("20"), price=Decimal("2000")),
            ]
        )

        self.stdout.write(self.style.SUCCESS("Mock data loaded successfully."))
