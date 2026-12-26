from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
    path("shops/<slug:slug>/", views.shop_detail, name="shop_detail"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("shop/products/new/", views.product_create, name="product_create"),
    path("shop/products/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("shop/products/<int:pk>/delete/", views.product_delete, name="product_delete"),
    path("shop/profile/", views.shop_profile, name="shop_profile"),
    path("shop/payout/", views.payout_request, name="payout_request"),
    path("orders/<int:pk>/status/", views.update_order_status, name="update_order_status"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
]
