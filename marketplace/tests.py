from django.contrib.auth import get_user_model
from django.test import TestCase
from django.template.loader import get_template
from django.urls import reverse
from .models import Order, Product, ShopProfile


class MarketplaceTests(TestCase):
    def test_all_marketplace_templates_compile(self):
        names = [
            "base.html", "home.html", "signup.html", "login.html", "product_detail.html",
            "shop_detail.html", "shop_dashboard.html", "customer_dashboard.html", "product_form.html",
            "shop_profile.html", "payout_form.html", "order_detail.html",
        ]
        for name in names:
            with self.subTest(template=name):
                get_template(f"marketplace/{name}")

    def test_storefront_and_shop_dashboard_render(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        user = get_user_model().objects.create_user(username="seller", password="safe-password-123")
        user.customer_profile.role = "shopkeeper"
        user.customer_profile.save(update_fields=["role"])
        ShopProfile.objects.create(owner=user, name="Seller Shop")
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)

    def test_signup_creates_shopkeeper_shop(self):
        response = self.client.post(reverse("signup"), {
            "username": "seller", "email": "seller@example.com", "phone": "+923001234567",
            "role": "shopkeeper", "shop_name": "Test Shop",
            "password1": "A-very-strong-demo-password-2026", "password2": "A-very-strong-demo-password-2026",
        })
        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(username="seller")
        self.assertEqual(user.customer_profile.role, "shopkeeper")
        self.assertEqual(user.shop.name, "Test Shop")

    def test_product_creation_is_shop_scoped(self):
        user = get_user_model().objects.create_user(username="seller", password="safe-password-123")
        user.customer_profile.role = "shopkeeper"
        user.customer_profile.save(update_fields=["role"])
        shop = ShopProfile.objects.create(owner=user, name="Seller Shop")
        self.client.force_login(user)
        response = self.client.post(reverse("product_create"), {
            "title": "Tea", "description": "Fresh tea", "price": "500.00",
            "discount_percent": "10", "stock": "8", "is_active": "on",
        })
        self.assertEqual(response.status_code, 302)
        product = Product.objects.get(title="Tea")
        self.assertEqual(product.shop, shop)
        self.assertEqual(str(product.sale_price), "450.00")

    def test_customer_order_reduces_stock(self):
        seller = get_user_model().objects.create_user(username="seller", password="safe-password-123")
        seller.customer_profile.role = "shopkeeper"
        seller.customer_profile.save(update_fields=["role"])
        shop = ShopProfile.objects.create(owner=seller, name="Seller Shop")
        product = Product.objects.create(shop=shop, title="Tea", description="Fresh tea", price="500.00", discount_percent="10", stock=4)
        customer = get_user_model().objects.create_user(username="buyer", password="safe-password-123")
        self.client.force_login(customer)
        response = self.client.post(reverse("product_detail", args=[product.pk]), {
            "quantity": "2", "delivery_address": "Lahore, Pakistan",
        })
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(customer=customer, shop=shop)
        self.assertEqual(order.total, 900)
        product.refresh_from_db()
        self.assertEqual(product.stock, 2)
