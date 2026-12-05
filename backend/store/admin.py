from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Grocery profile", {"fields": ("role","phone","is_verified")}),)
    list_display = ("email","username","role","is_active","is_verified")
    ordering = ("email",)
for model in [Category,Product,CustomerAddress,Cart,CartItem,Order,OrderItem,InventoryTransaction,Payment,OrderStatusHistory]:
    admin.site.register(model)
