from django.contrib import admin
from .models import CustomerProfile, Order, OrderItem, PayoutRequest, PlatformSettings, Product, ShopProfile


class ProductInline(admin.TabularInline):
    model = Product
    extra = 0


@admin.register(ShopProfile)
class ShopProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "is_active", "commission_percent", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "owner__username", "owner__email")
    inlines = (ProductInline,)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "shop", "price", "discount_percent", "stock", "is_active")
    list_filter = ("is_active", "shop")
    search_fields = ("title", "shop__name")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("title_snapshot", "unit_price", "quantity")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "shop", "status", "total", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("customer__username", "shop__name")
    inlines = (OrderItemInline,)


@admin.register(PayoutRequest)
class PayoutRequestAdmin(admin.ModelAdmin):
    list_display = ("shop", "amount", "provider", "status", "requested_at")
    list_filter = ("status", "provider")
    search_fields = ("shop__name", "account_title")


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone", "phone_verified")
    list_filter = ("role", "phone_verified")
    search_fields = ("user__username", "user__email", "phone")


@admin.register(PlatformSettings)
class PlatformSettingsAdmin(admin.ModelAdmin):
    list_display = ("fee_mode", "commission_percent", "monthly_rent")
