from django.db.models import Prefetch
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Order, OrderItem
from .serializers import OrderInputSerializer, OrderSerializer, UserSerializer


class StoreTokenSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        response = super().validate(attrs)
        response["user"] = UserSerializer(self.user).data
        return response


class LoginView(TokenObtainPairView):
    serializer_class = StoreTokenSerializer


class OrderViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,
                   mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = OrderSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        lines = OrderItem.objects.select_related("product")
        return Order.objects.filter(user=self.request.user).order_by("-id").prefetch_related(
            Prefetch("items", queryset=lines)
        )

    def create(self, request, *args, **kwargs):
        order_input = OrderInputSerializer(data=request.data)
        order_input.is_valid(raise_exception=True)
        order = order_input.save(user=request.user)
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
