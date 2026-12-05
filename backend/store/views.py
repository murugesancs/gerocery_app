from decimal import Decimal, ROUND_HALF_UP
from django.db import transaction
from django.db.models import F, Sum
from django.utils import timezone
from rest_framework import generics, viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import *
from .serializers import *
from .permissions import IsAdminRole, IsStaffOrAdmin

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = UserCreateSerializer
    permission_classes = [IsAdminRole]

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    def get_permissions(self):
        return [IsAuthenticated()] if self.request.method in ["POST","PUT","PATCH","DELETE"] else [AllowAny()]

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category").filter(is_active=True)
    serializer_class = ProductSerializer
    filterset_fields = ["category","is_active"]
    search_fields = ["product_name","sku","category__category_name"]
    def get_permissions(self):
        if self.request.method in ["POST","PUT","PATCH","DELETE"]: return [IsStaffOrAdmin()]
        return [AllowAny()]
    def perform_create(self, serializer): serializer.save(created_by=self.request.user)

class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self): return CustomerAddress.objects.filter(customer=self.request.user)
    def perform_create(self, serializer): serializer.save(customer=self.request.user)

class CartViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    def list(self, request):
        cart, _ = Cart.objects.get_or_create(customer=request.user)
        return Response(CartSerializer(cart).data)
    @action(detail=False, methods=["post"], url_path="items")
    def add_item(self, request):
        product_id = request.data.get("product")
        qty = int(request.data.get("quantity", 1))
        if qty < 1: return Response({"detail":"Quantity must be at least 1"}, status=400)
        try: product = Product.objects.get(pk=product_id, is_active=True)
        except Product.DoesNotExist: return Response({"detail":"Product not found"}, status=404)
        if product.is_expired: return Response({"detail":"Expired product cannot be sold"}, status=400)
        cart, _ = Cart.objects.get_or_create(customer=request.user)
        item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={"quantity":qty})
        if not created: item.quantity += qty; item.save()
        return Response(CartSerializer(cart).data)
    @action(detail=False, methods=["delete"], url_path=r"items/(?P<item_id>[^/.]+)")
    def remove_item(self, request, item_id=None):
        CartItem.objects.filter(cart__customer=request.user, pk=item_id).delete()
        return Response({"detail":"Cart item removed"})

class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        u = self.request.user
        qs = Order.objects.select_related("customer","address").prefetch_related("items")
        if u.is_superuser or u.role == "admin": return qs
        if u.role == "staff": return qs
        if u.role == "delivery": return qs.filter(delivery_person=u)
        return qs.filter(customer=u)
    @action(detail=False, methods=["post"], url_path="checkout")
    @transaction.atomic
    def checkout(self, request):
        cart = Cart.objects.filter(customer=request.user).first()
        if not cart or not cart.items.exists(): return Response({"detail":"Cart is empty"}, status=400)
        address_id = request.data.get("address")
        try: address = CustomerAddress.objects.get(pk=address_id, customer=request.user)
        except CustomerAddress.DoesNotExist: return Response({"detail":"Select a valid delivery address"}, status=400)
        order_type = request.data.get("order_type","retail")
        if order_type not in ["retail","wholesale"]: return Response({"detail":"Invalid order type"}, status=400)
        discount = Decimal(str(request.data.get("discount", "0")))
        if discount < 0: return Response({"detail":"Invalid discount"}, status=400)
        order = Order.objects.create(customer=request.user, address=address, order_type=order_type, discount=discount)
        subtotal = Decimal("0.00")
        for ci in cart.items.select_related("product"):
            p = Product.objects.select_for_update().get(pk=ci.product_id)
            if p.is_expired: raise ValueError(f"{p.product_name} is expired")
            if p.stock < ci.quantity: raise ValueError(f"Insufficient stock for {p.product_name}")
            price = p.wholesale_price if order_type == "wholesale" and p.wholesale_price > 0 else p.retail_price
            line = price * ci.quantity; subtotal += line
            OrderItem.objects.create(order=order, product=p, quantity=ci.quantity, unit_price=price, line_total=line)
            p.stock -= ci.quantity; p.save(update_fields=["stock"])
            InventoryTransaction.objects.create(product=p, updated_by=request.user, quantity_changed=-ci.quantity, transaction_type="sale", note=f"Order #{order.id}")
        if discount > subtotal: raise ValueError("Discount cannot exceed subtotal")
        order.subtotal = subtotal
        order.discount = discount
        order.total_amount = (subtotal-discount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        order.save()
        Payment.objects.create(order=order, amount=order.total_amount, payment_method=request.data.get("payment_method","cash"), payment_status="pending")
        cart.items.all().delete()
        OrderStatusHistory.objects.create(order=order, updated_by=request.user, status="pending")
        return Response(OrderSerializer(order).data, status=201)
    @action(detail=True, methods=["patch"], permission_classes=[IsStaffOrAdmin], url_path="status")
    def update_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get("status")
        if new_status not in dict(Order.STATUS): return Response({"detail":"Invalid status"}, status=400)
        order.status = new_status
        if request.data.get("delivery_person") and (request.user.role == "admin" or request.user.is_superuser):
            order.delivery_person_id = request.data["delivery_person"]
        order.save()
        OrderStatusHistory.objects.create(order=order, updated_by=request.user, status=new_status)
        return Response(OrderSerializer(order).data)

@api_view(["GET"])
@permission_classes([IsStaffOrAdmin])
def inventory_alerts(request):
    today = timezone.localdate()
    products = Product.objects.all()
    return Response({
      "low_stock": ProductSerializer(products.filter(stock__lte=F("low_stock_threshold")), many=True).data,
      "out_of_stock": ProductSerializer(products.filter(stock=0), many=True).data,
      "expired": ProductSerializer(products.filter(expiry_date__lt=today), many=True).data,
      "expiring_soon": ProductSerializer(products.filter(expiry_date__gte=today, expiry_date__lte=today+timezone.timedelta(days=30)), many=True).data,
    })

@api_view(["GET"])
@permission_classes([IsStaffOrAdmin])
def dashboard(request):
    return Response({
      "products": Product.objects.count(),
      "customers": User.objects.filter(role="customer").count(),
      "staff": User.objects.filter(role="staff").count(),
      "delivery_users": User.objects.filter(role="delivery").count(),
      "orders": Order.objects.count(),
      "pending_orders": Order.objects.filter(status="pending").count(),
      "sales_total": Order.objects.exclude(status="cancelled").aggregate(total=Sum("total_amount"))["total"] or 0,
    })
