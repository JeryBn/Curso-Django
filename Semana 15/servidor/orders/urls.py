from django.urls import path
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenBlacklistView, TokenRefreshView

from .views import LoginView, OrderViewSet

router = SimpleRouter()
router.register("orders", OrderViewSet, basename="order")
urlpatterns = [
    path("token/", LoginView.as_view(), name="store-login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="store-refresh"),
    path("token/logout/", TokenBlacklistView.as_view(), name="store-logout"),
    *router.urls,
]
