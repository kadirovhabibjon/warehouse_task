from django.db import models


class Product(models.Model):
    product_name = models.CharField(max_length=255)
    product_code = models.PositiveBigIntegerField(unique=True)

    class Meta:
        db_table = "products"
        ordering = ["id"]

    def __str__(self):
        return f"{self.product_name} ({self.product_code})"


class Material(models.Model):
    material_name = models.CharField(max_length=255, unique=True)

    class Meta:
        db_table = "materials"
        ordering = ["id"]

    def __str__(self):
        return self.material_name


class ProductMaterial(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="product_materials",
    )
    material = models.ForeignKey(
        Material,
        on_delete=models.CASCADE,
        related_name="product_materials",
    )
    quantity = models.DecimalField(max_digits=12, decimal_places=3)

    class Meta:
        db_table = "product_materials"
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "material"],
                name="unique_product_material",
            )
        ]

    def __str__(self):
        return f"{self.product} -> {self.material}: {self.quantity}"


class Warehouse(models.Model):
    material = models.ForeignKey(
        Material,
        on_delete=models.PROTECT,
        related_name="warehouse_batches",
    )
    remainder = models.DecimalField(max_digits=14, decimal_places=3)
    price = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        db_table = "warehouses"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(remainder__gte=0),
                name="warehouse_remainder_non_negative",
            ),
            models.CheckConstraint(
                condition=models.Q(price__gte=0),
                name="warehouse_price_non_negative",
            ),
        ]

    def __str__(self):
        return f"Warehouse #{self.pk}: {self.material} / {self.remainder}"
