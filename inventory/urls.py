from django.urls import path

from .views import HealthAPIView, WarehouseCalculateAPIView

urlpatterns = [
    path("health/", HealthAPIView.as_view(), name="health"),
    path(
        "warehouse/calculate/",
        WarehouseCalculateAPIView.as_view(),
        name="warehouse-calculate",
    ),
]
