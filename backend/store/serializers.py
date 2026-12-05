from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import *
User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    class Meta:
        model = User
        fields = ["id","username","email","phone","password"]
    def create(self, validated_data):
        return User.objects.create_user(**validated_data, role="customer")
class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    class Meta:
        model = User
        fields = ["id","username","email","phone","role","password","is_active"]
    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data); user.set_password(password); user.save(); return user
class CategorySerializer(serializers.ModelSerializer):
    class Meta: model = Category; fields = "__all__"
class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.category_name", read_only=True)
    is_expired = serializers.ReadOnlyField()
    class Meta: model = Product; fields = "__all__"; read_only_fields = ["created_by","created_at"]
class AddressSerializer(serializers.ModelSerializer):
    class Meta: model = CustomerAddress; fields = "__all__"; read_only_fields = ["customer"]
class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.product_name", read_only=True)
    retail_price = serializers.DecimalField(source="product.retail_price", max_digits=10, decimal_places=2, read_only=True)
    class Meta: model = CartItem; fields = ["id","product","product_name","retail_price","quantity"]
class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    class Meta: model = Cart; fields = ["id","items","updated_at"]
class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.product_name", read_only=True)
    class Meta: model = OrderItem; fields = ["id","product","product_name","quantity","unit_price","line_total"]
class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    customer_email = serializers.EmailField(source="customer.email", read_only=True)
    class Meta: model = Order; fields = "__all__"
class PaymentSerializer(serializers.ModelSerializer):
    class Meta: model = Payment; fields = "__all__"
