from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Material",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("material_name", models.CharField(max_length=255, unique=True)),
            ],
            options={"db_table": "materials", "ordering": ["id"]},
        ),
        migrations.CreateModel(
            name="Product",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("product_name", models.CharField(max_length=255)),
                ("product_code", models.PositiveBigIntegerField(unique=True)),
            ],
            options={"db_table": "products", "ordering": ["id"]},
        ),
        migrations.CreateModel(
            name="ProductMaterial",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.DecimalField(decimal_places=3, max_digits=12)),
                ("material", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="product_materials", to="inventory.material")),
                ("product", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="product_materials", to="inventory.product")),
            ],
            options={"db_table": "product_materials", "ordering": ["id"]},
        ),
        migrations.CreateModel(
            name="Warehouse",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("remainder", models.DecimalField(decimal_places=3, max_digits=14)),
                ("price", models.DecimalField(decimal_places=2, max_digits=14)),
                ("material", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="warehouse_batches", to="inventory.material")),
            ],
            options={"db_table": "warehouses", "ordering": ["id"]},
        ),
        migrations.AddConstraint(
            model_name="productmaterial",
            constraint=models.UniqueConstraint(fields=("product", "material"), name="unique_product_material"),
        ),
        migrations.AddConstraint(
            model_name="warehouse",
            constraint=models.CheckConstraint(condition=models.Q(("remainder__gte", 0)), name="warehouse_remainder_non_negative"),
        ),
        migrations.AddConstraint(
            model_name="warehouse",
            constraint=models.CheckConstraint(condition=models.Q(("price__gte", 0)), name="warehouse_price_non_negative"),
        ),
    ]
