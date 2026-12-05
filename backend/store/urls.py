from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *
from .otp_views import register_send_otp, register_verify_otp, password_send_otp, password_verify_otp, password_reset
router = DefaultRouter()
router.register("users", UserViewSet, basename="users")
router.register("categories", CategoryViewSet)
router.register("products", ProductViewSet)
router.register("addresses", AddressViewSet, basename="addresses")
router.register("cart", CartViewSet, basename="cart")
router.register("orders", OrderViewSet, basename="orders")
urlpatterns = [
 path("auth/register/send-otp/", register_send_otp),
 path("auth/register/verify-otp/", register_verify_otp),
 path("auth/password/send-otp/", password_send_otp),
 path("auth/password/verify-otp/", password_verify_otp),
 path("auth/password/reset/", password_reset),
 path("register/", RegisterView.as_view()),
 path("inventory/alerts/", inventory_alerts),
 path("dashboard/", dashboard),
 path("", include(router.urls)),
]
