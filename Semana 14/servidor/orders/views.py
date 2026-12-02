from django.db.models import Prefetch
from rest_framework import mixins, status, viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order, OrderItem
from .serializers import CredentialsSerializer, OrderInputSerializer, OrderSerializer, UserSerializer


class LoginView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [AllowAny]

    def post(self, request):
        credentials = CredentialsSerializer(data=request.data, context={"request": request})
        credentials.is_valid(raise_exception=True)
        user = credentials.validated_data["user"]
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"user": UserSerializer(user).data, "token": token.key})


class OrderViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,
                   mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = OrderSerializer
    authentication_classes = [TokenAuthentication]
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
