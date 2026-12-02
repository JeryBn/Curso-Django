from collections import Counter
from decimal import Decimal

from django.contrib.auth import authenticate, get_user_model
from django.db import transaction
from django.db.models import F
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed

from catalog.models import Product

from .models import Order, OrderItem


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ("id", "username", "is_staff")


class CredentialsSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        user = authenticate(request=self.context["request"], **attrs)
        if user is None:
            raise AuthenticationFailed("Datos de ingreso incorrectos.")
        return {"user": user}


class LineInputSerializer(serializers.Serializer):
    product = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1, max_value=999)


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name")

    class Meta:
        model = OrderItem
        fields = ("product", "product_name", "quantity", "unit_price")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ("id", "status", "created_at", "total", "items")


class OrderInputSerializer(serializers.Serializer):
    items = LineInputSerializer(many=True, allow_empty=False, max_length=100)

    @transaction.atomic
    def create(self, validated_data):
        quantities = Counter()
        for item in validated_data["items"]:
            quantities[item["product"]] += item["quantity"]

        lines = []
        total = Decimal("0")
        for product_id, quantity in sorted(quantities.items()):
            products = Product.objects.filter(pk=product_id, stock__gte=quantity)
            if not products.update(stock=F("stock") - quantity):
                raise serializers.ValidationError({
                    "items": [f"Existencias insuficientes o producto inválido ({product_id})."]
                })
            product = Product.objects.get(pk=product_id)
            lines.append(OrderItem(product=product, quantity=quantity, unit_price=product.price))
            total += product.price * quantity

        order = Order.objects.create(user=validated_data["user"], total=total)
        for line in lines:
            line.order = order
        OrderItem.objects.bulk_create(lines)
        return order
