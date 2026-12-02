from django.db.models import ProtectedError
from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Category, Product
from .permissions import CatalogPermission
from .serializers import CategorySerializer, ProductSerializer


class CatalogViewSet(viewsets.ModelViewSet):
    authentication_classes = [JWTAuthentication]
    permission_classes = [CatalogPermission]
    pagination_class = None

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as error:
            raise ValidationError("El registro tiene referencias activas.") from error


class CategoryViewSet(CatalogViewSet):
    queryset = Category.objects.order_by("name")
    serializer_class = CategorySerializer


class ProductViewSet(CatalogViewSet):
    queryset = Product.objects.select_related("category").order_by("id")
    serializer_class = ProductSerializer

    def get_queryset(self):
        category = self.request.query_params.get("category")
        if category and not category.isdecimal():
            raise ValidationError({"category": "Categoría inválida."})
        return self.queryset.filter(category_id=category) if category else self.queryset
