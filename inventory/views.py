from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Product, ProductMaterial, Warehouse
from .serializers import (
    ProductRequestSerializer,
    WarehouseCalculationResponseSerializer,
)
from .services import allocate_materials


class WarehouseCalculateAPIView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(
        request=ProductRequestSerializer(many=True),
        responses={200: WarehouseCalculationResponseSerializer},
        examples=[
            OpenApiExample(
                "Task sample request",
                value=[
                    {"product_code": 238923, "quantity": 30},
                    {"product_code": 498723, "quantity": 20},
                ],
                request_only=True,
            )
        ],
        description=(
            "Calculates required materials and allocates them from warehouse "
            "batches without changing Warehouse.remainder in the database. "
            "A single object or a list of objects is accepted."
        ),
    )
    def post(self, request):
        payload = request.data
        many = isinstance(payload, list)
        serializer = ProductRequestSerializer(data=payload, many=many)
        serializer.is_valid(raise_exception=True)

        requested_products = serializer.validated_data
        if not many:
            requested_products = [requested_products]

        requested_codes = [item["product_code"] for item in requested_products]
        product_rows = list(
            Product.objects.filter(product_code__in=requested_codes).values(
                "id", "product_name", "product_code"
            )
        )
        found_codes = {row["product_code"] for row in product_rows}
        missing_codes = [code for code in requested_codes if code not in found_codes]
        if missing_codes:
            return Response(
                {
                    "detail": "Product not found.",
                    "product_codes": list(dict.fromkeys(missing_codes)),
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        product_ids = [row["id"] for row in product_rows]
        relation_rows = list(
            ProductMaterial.objects.filter(product_id__in=product_ids)
            .select_related("material")
            .order_by("id")
            .values(
                "id",
                "product_id",
                "material_id",
                "material__material_name",
                "quantity",
            )
        )
        product_materials = [
            {
                "id": row["id"],
                "product_id": row["product_id"],
                "material_id": row["material_id"],
                "material_name": row["material__material_name"],
                "quantity": row["quantity"],
            }
            for row in relation_rows
        ]

        material_ids = {row["material_id"] for row in product_materials}
        warehouse_rows = list(
            Warehouse.objects.filter(material_id__in=material_ids)
            .order_by("id")
            .values("id", "material_id", "remainder", "price")
        )

        response_data = allocate_materials(
            requested_products=requested_products,
            products=product_rows,
            product_materials=product_materials,
            warehouses=warehouse_rows,
        )
        return Response(response_data, status=status.HTTP_200_OK)


class HealthAPIView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(responses={200: dict})
    def get(self, request):
        return Response({"status": "ok"})
