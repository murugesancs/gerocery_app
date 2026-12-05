from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.contrib import messages
from django.apps import apps

from .decorators import role_required
from .forms import StaffCreateForm
from .models import UserProfile


# Safely retrieve model counts
def get_count(model_name):

    try:
        model = apps.get_model("grocery", model_name)
        return model.objects.count()

    except LookupError:
        return 0


# Main dashboard redirect
@login_required
def dashboard(request):

    if request.user.is_superuser:
        return redirect("admin_dashboard")

    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if profile.role == "ADMIN":
        return redirect("admin_dashboard")

    elif profile.role == "STAFF":
        return redirect("staff_dashboard")

    elif profile.role == "DELIVERY":
        return redirect("delivery_dashboard")

    return redirect("customer_dashboard")


# ADMIN DASHBOARD
@login_required
@role_required("ADMIN")
def admin_dashboard(request):

    context = {
        "total_products": get_count("Product"),
        "total_customers": get_count("Customer"),
        "total_orders": get_count("Order"),
        "total_staff": UserProfile.objects.filter(role="STAFF").count(),
        "total_delivery": UserProfile.objects.filter(role="DELIVERY").count(),
    }

    return render(request, "dashboards/admin_dashboard.html", context)


# CREATE STAFF
@login_required
@role_required("ADMIN")
def create_staff(request):

    if request.method == "POST":

        form = StaffCreateForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(request, "Staff account created successfully!")

            return redirect("admin_dashboard")

    else:

        form = StaffCreateForm()

    return render(request, "dashboards/create_staff.html", {"form": form})


# STAFF DASHBOARD
@login_required
@role_required("STAFF")
def staff_dashboard(request):

    context = {
        "total_products": get_count("Product"),
        "total_orders": get_count("Order"),
    }

    return render(request, "dashboards/staff_dashboard.html", context)


# DELIVERY DASHBOARD
@login_required
@role_required("DELIVERY")
def delivery_dashboard(request):

    return render(request, "dashboards/delivery_dashboard.html")


# CUSTOMER DASHBOARD
@login_required
@role_required("CUSTOMER")
def customer_dashboard(request):

    return render(request, "dashboards/customer_dashboard.html")


# LOGOUT
@login_required
def logout_view(request):

    logout(request)

    return redirect("login")
