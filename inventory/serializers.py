from rest_framework import serializers


class ProductRequestSerializer(serializers.Serializer):
    product_code = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1)


class ProductMaterialResultSerializer(serializers.Serializer):
    warehouse_id = serializers.IntegerField(allow_null=True)
    material_name = serializers.CharField()
    qty = serializers.FloatField()
    price = serializers.FloatField(allow_null=True)


class ProductResultSerializer(serializers.Serializer):
    product_name = serializers.CharField()
    product_qty = serializers.IntegerField()
    product_materials = ProductMaterialResultSerializer(many=True)


class WarehouseCalculationResponseSerializer(serializers.Serializer):
    result = ProductResultSerializer(many=True)
