from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import LoginView, OrderViewSet

router = SimpleRouter()
router.register("orders", OrderViewSet, basename="order")
urlpatterns = [path("login/", LoginView.as_view(), name="store-login"), *router.urls]
