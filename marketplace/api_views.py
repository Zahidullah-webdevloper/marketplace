from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied
from .models import Order, Product
from .serializers import OrderSerializer, ProductSerializer


class IsShopkeeperOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
            or request.user.is_authenticated
            and hasattr(request.user, "customer_profile")
            and request.user.customer_profile.role == "shopkeeper"
            and hasattr(request.user, "shop")
        )

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_staff or obj.shop.owner_id == request.user.id


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsShopkeeperOrReadOnly]

    def get_queryset(self):
        products = Product.objects.filter(is_active=True, shop__is_active=True).select_related("shop")
        if self.request.user.is_authenticated and self.request.user.is_staff:
            return Product.objects.select_related("shop")
        return products

    def perform_create(self, serializer):
        if self.request.user.is_staff and not hasattr(self.request.user, "shop"):
            raise PermissionDenied("Create products through a shopkeeper account.")
        shop = self.request.user.shop
        serializer.save(shop=shop)

    def perform_update(self, serializer):
        if serializer.instance.shop.owner_id != self.request.user.id and not self.request.user.is_staff:
            raise PermissionDenied("You can only edit products in your own shop.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.shop.owner_id != self.request.user.id and not self.request.user.is_staff:
            raise PermissionDenied("You can only remove products in your own shop.")
        instance.delete()


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        orders = Order.objects.select_related("shop", "customer").prefetch_related("items")
        if self.request.user.is_staff:
            return orders
        if hasattr(self.request.user, "shop"):
            return orders.filter(shop=self.request.user.shop)
        return orders.filter(customer=self.request.user)
