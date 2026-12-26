from decimal import Decimal
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify


class CustomerProfile(models.Model):
    CUSTOMER = "customer"
    SHOPKEEPER = "shopkeeper"
    ROLE_CHOICES = [(CUSTOMER, "Customer"), (SHOPKEEPER, "Shopkeeper")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="customer_profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=CUSTOMER)
    phone = models.CharField(max_length=20, blank=True)
    phone_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class ShopProfile(models.Model):
    owner = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shop")
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    commission_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("10.00"), validators=[MinValueValidator(0), MaxValueValidator(100)])
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "shop"
            candidate, suffix = base, 2
            while ShopProfile.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate, suffix = f"{base}-{suffix}", suffix + 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class PlatformSettings(models.Model):
    PERCENTAGE = "percentage"
    MONTHLY_RENT = "monthly_rent"
    FEE_CHOICES = [(PERCENTAGE, "Commission percentage"), (MONTHLY_RENT, "Monthly rent")]
    fee_mode = models.CharField(max_length=20, choices=FEE_CHOICES, default=PERCENTAGE)
    commission_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("10.00"), validators=[MinValueValidator(0), MaxValueValidator(100)])
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(0)])

    def __str__(self):
        return "Marketplace fee settings"


class Product(models.Model):
    shop = models.ForeignKey(ShopProfile, on_delete=models.CASCADE, related_name="products")
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, blank=True)
    description = models.TextField()
    image = models.ImageField(upload_to="products/%Y/%m/", blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(0), MaxValueValidator(100)])
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def sale_price(self):
        return (self.price * (Decimal("100") - self.discount_percent) / Decimal("100")).quantize(Decimal("0.01"))

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:190]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Order(models.Model):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    STATUS_CHOICES = [(value, value.title()) for value in (PENDING, CONFIRMED, SHIPPED, COMPLETED, CANCELLED)]
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="marketplace_orders")
    shop = models.ForeignKey(ShopProfile, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    delivery_address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.pk} - {self.status}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    title_snapshot = models.CharField(max_length=180)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    @property
    def line_total(self):
        return self.unit_price * self.quantity


class PayoutRequest(models.Model):
    PROVIDER_CHOICES = [("jazzcash", "JazzCash"), ("easypaisa", "Easypaisa"), ("bank", "Bank transfer")]
    STATUS_CHOICES = [("pending", "Pending"), ("approved", "Approved"), ("paid", "Paid"), ("rejected", "Rejected")]
    shop = models.ForeignKey(ShopProfile, on_delete=models.CASCADE, related_name="payout_requests")
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("1.00"))])
    provider = models.CharField(max_length=20, choices=PROVIDER_CHOICES)
    account_title = models.CharField(max_length=120)
    account_number = models.CharField(max_length=80)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    requested_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.shop.name}: PKR {self.amount} ({self.status})"
