from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CheckoutForm, PayoutRequestForm, ProductForm, ShopProfileForm, SignUpForm
from .models import CustomerProfile, Order, OrderItem, PayoutRequest, Product, ShopProfile


def home(request):
    products = Product.objects.filter(is_active=True, shop__is_active=True).select_related("shop").order_by("-created_at")
    query = request.GET.get("q", "").strip()
    if query:
        products = products.filter(title__icontains=query) | products.filter(description__icontains=query) | products.filter(shop__name__icontains=query)
    return render(request, "marketplace/home.html", {"products": products[:12], "shops": ShopProfile.objects.filter(is_active=True).order_by("name")[:6], "query": query})


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save()
            profile = user.customer_profile
            profile.role = form.cleaned_data["role"]
            profile.phone = form.cleaned_data["phone"]
            profile.save()
            if profile.role == CustomerProfile.SHOPKEEPER:
                ShopProfile.objects.create(owner=user, name=form.cleaned_data["shop_name"])
        login(request, user)
        messages.success(request, "Your Pak Bazer account is ready.")
        return redirect("dashboard")
    return render(request, "marketplace/signup.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    error = ""
    if request.method == "POST":
        user = authenticate(request, username=request.POST.get("username", "").strip(), password=request.POST.get("password", ""))
        if user is not None:
            login(request, user)
            return redirect(request.GET.get("next") or "dashboard")
        error = "Username or password was not accepted."
    return render(request, "marketplace/login.html", {"error": error})


@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect("home")


def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related("shop"), pk=pk, is_active=True, shop__is_active=True)
    form = CheckoutForm(request.POST or None)
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"{reverse_login()}?next={request.path}")
        if not form.is_valid():
            return render(request, "marketplace/product_detail.html", {"product": product, "form": form})
        quantity = form.cleaned_data["quantity"]
        with transaction.atomic():
            locked_product = Product.objects.select_for_update().get(pk=product.pk)
            if quantity > locked_product.stock:
                form.add_error("quantity", "Not enough stock is currently available.")
            else:
                total = locked_product.sale_price * quantity
                order = Order.objects.create(customer=request.user, shop=locked_product.shop, total=total, delivery_address=form.cleaned_data["delivery_address"])
                OrderItem.objects.create(order=order, product=locked_product, title_snapshot=locked_product.title, unit_price=locked_product.sale_price, quantity=quantity)
                locked_product.stock -= quantity
                locked_product.save(update_fields=["stock", "updated_at"])
                messages.success(request, f"Order #{order.pk} placed. Payment method and collection will be confirmed by the shop.")
                return redirect("order_detail", pk=order.pk)
    return render(request, "marketplace/product_detail.html", {"product": product, "form": form})


def reverse_login():
    from django.urls import reverse
    return reverse("login")


def shop_detail(request, slug):
    shop = get_object_or_404(ShopProfile, slug=slug, is_active=True)
    products = shop.products.filter(is_active=True)
    return render(request, "marketplace/shop_detail.html", {"shop": shop, "products": products})


@login_required
def dashboard(request):
    profile = request.user.customer_profile
    if profile.role == CustomerProfile.SHOPKEEPER:
        shop = get_object_or_404(ShopProfile, owner=request.user)
        products = shop.products.order_by("-created_at")
        orders = shop.orders.prefetch_related("items").order_by("-created_at")
        stats = {"products": products.count(), "orders": orders.count(), "pending": orders.filter(status=Order.PENDING).count(), "sales": orders.exclude(status=Order.CANCELLED).aggregate(value=Sum("total"))["value"] or Decimal("0.00")}
        context = {"shop": shop, "products": products, "orders": orders[:10], "payouts": shop.payout_requests.order_by("-requested_at")[:5], "stats": stats}
        return render(request, "marketplace/shop_dashboard.html", context)
    orders = request.user.marketplace_orders.select_related("shop").prefetch_related("items").order_by("-created_at")
    return render(request, "marketplace/customer_dashboard.html", {"orders": orders})


@login_required
def product_create(request):
    shop = _require_shop(request.user)
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        product = form.save(commit=False)
        product.shop = shop
        product.save()
        messages.success(request, "Product added to your shop.")
        return redirect("dashboard")
    return render(request, "marketplace/product_form.html", {"form": form, "heading": "Add a product"})


@login_required
def product_edit(request, pk):
    shop = _require_shop(request.user)
    product = get_object_or_404(Product, pk=pk, shop=shop)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product updated.")
        return redirect("dashboard")
    return render(request, "marketplace/product_form.html", {"form": form, "heading": "Edit product"})


@login_required
@require_POST
def product_delete(request, pk):
    shop = _require_shop(request.user)
    product = get_object_or_404(Product, pk=pk, shop=shop)
    product.is_active = False
    product.save(update_fields=["is_active", "updated_at"])
    messages.success(request, "Product removed from the storefront. Its order history is preserved.")
    return redirect("dashboard")


@login_required
def shop_profile(request):
    shop = _require_shop(request.user)
    form = ShopProfileForm(request.POST or None, instance=shop)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Shop profile saved.")
        return redirect("dashboard")
    return render(request, "marketplace/shop_profile.html", {"form": form})


@login_required
def payout_request(request):
    shop = _require_shop(request.user)
    form = PayoutRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        payout = form.save(commit=False)
        payout.shop = shop
        payout.save()
        messages.success(request, "Withdrawal request sent to the administrator for review.")
        return redirect("dashboard")
    return render(request, "marketplace/payout_form.html", {"form": form})


@login_required
@require_POST
def update_order_status(request, pk):
    shop = _require_shop(request.user)
    order = get_object_or_404(Order, pk=pk, shop=shop)
    status = request.POST.get("status")
    allowed = {Order.CONFIRMED, Order.SHIPPED, Order.COMPLETED, Order.CANCELLED}
    if status not in allowed:
        raise Http404("Invalid order status")
    order.status = status
    order.save(update_fields=["status"])
    messages.success(request, f"Order #{order.pk} updated to {status}.")
    return redirect("dashboard")


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.select_related("shop", "customer").prefetch_related("items"), pk=pk)
    if not (request.user.is_staff or order.customer_id == request.user.id or order.shop.owner_id == request.user.id):
        raise PermissionDenied
    return render(request, "marketplace/order_detail.html", {"order": order})


def _require_shop(user):
    try:
        profile = user.customer_profile
        if profile.role != CustomerProfile.SHOPKEEPER:
            raise PermissionDenied("A shopkeeper account is required.")
        return user.shop
    except (CustomerProfile.DoesNotExist, ShopProfile.DoesNotExist):
        raise PermissionDenied("A shopkeeper account is required.")
