from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    path(
        "login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"
    ),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("create-staff/", views.create_staff, name="create_staff"),
    path("staff-dashboard/", views.staff_dashboard, name="staff_dashboard"),
    path("delivery-dashboard/", views.delivery_dashboard, name="delivery_dashboard"),
    path("customer-dashboard/", views.customer_dashboard, name="customer_dashboard"),
]
