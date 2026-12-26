from rest_framework import serializers
from .models import Order, OrderItem, Product, ShopProfile


class ShopSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShopProfile
        fields = ("id", "name", "slug", "description")


class ProductSerializer(serializers.ModelSerializer):
    shop = ShopSerializer(read_only=True)
    sale_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Product
        fields = ("id", "shop", "title", "slug", "description", "image", "price", "discount_percent", "sale_price", "stock", "is_active", "created_at")
        read_only_fields = ("id", "slug", "created_at")


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ("title_snapshot", "unit_price", "quantity", "line_total")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shop = ShopSerializer(read_only=True)

    class Meta:
        model = Order
        fields = ("id", "shop", "status", "total", "delivery_address", "created_at", "items")
        read_only_fields = fields
