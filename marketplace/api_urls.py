from rest_framework.routers import DefaultRouter
from .api_views import OrderViewSet, ProductViewSet

router = DefaultRouter()
router.register("products", ProductViewSet, basename="api-product")
router.register("orders", OrderViewSet, basename="api-order")
urlpatterns = router.urls
