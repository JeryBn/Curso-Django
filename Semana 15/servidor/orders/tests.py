from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from catalog.models import Category, Product
from orders.models import Order
from django.test import TestCase


class OrderTests(TestCase):
    login_url = "/api/token/"
    scheme = "Bearer"
    token_field = "access"
    password = "Generated-for-isolated-tests-947"

    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        for name in ("alice", "bob", "staff"):
            User.objects.create_user(name, password=cls.password, is_staff=name == "staff")
        category = Category.objects.create(name="Audio")
        cls.product = Product.objects.create(
            name="Headphones", price="109.00", stock=1, category=category
        )

    def log_in(self, username="alice"):
        response = APIClient().post(self.login_url, {
            "username": username, "password": self.password,
        }, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["username"], username)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"{self.scheme} {response.data[self.token_field]}")
        return client, response.data

    def place(self, client, **extras):
        return client.post("/api/orders/", {
            "items": [{"product": self.product.pk, "quantity": 1}], **extras,
        }, format="json")

    def test_login_failure_and_order_permission(self):
        response = APIClient().post(self.login_url, {
            "username": "alice", "password": "invalid",
        }, format="json")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(APIClient().get("/api/orders/").status_code, 401)
        client, _ = self.log_in()
        self.assertEqual(client.get("/api/orders/").status_code, 200)

    def test_last_unit_and_order_total(self):
        alice, _ = self.log_in()
        first = self.place(alice)
        second = self.place(alice)
        self.assertEqual((first.status_code, second.status_code), (201, 400))
        self.assertEqual(first.data["status"], "pending")
        self.assertEqual(first.data["total"], "109.00")
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 0)
        self.assertEqual(Order.objects.count(), 1)

    def test_order_visibility(self):
        alice, _ = self.log_in()
        bob, _ = self.log_in("bob")
        order = self.place(alice)
        self.assertEqual(alice.get(f"/api/orders/{order.data['id']}/").status_code, 200)
        self.assertEqual(bob.get("/api/orders/").data, [])
        self.assertEqual(bob.get(f"/api/orders/{order.data['id']}/").status_code, 404)

    def test_unavailable_line_rolls_back_stock(self):
        alice, _ = self.log_in()
        response = alice.post("/api/orders/", {"items": [
            {"product": self.product.pk, "quantity": 1},
            {"product": self.product.pk + 1, "quantity": 1},
        ]}, format="json")
        self.assertEqual(response.status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)
        self.assertEqual(Order.objects.count(), 0)

    def test_total_is_always_calculated_by_server(self):
        client, _ = self.log_in()
        response = self.place(client, total="0.01")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["total"], "109.00")
        self.assertEqual(str(Order.objects.get().total), "109.00")

    def test_catalog_access_policy(self):
        anonymous = APIClient()
        self.assertEqual(anonymous.get("/api/products/").status_code, 200)
        data = {
            "name": "Cable", "price": "21.00", "stock": 2,
            "category_id": self.product.category_id,
        }
        customer, _ = self.log_in()
        staff, _ = self.log_in("staff")
        self.assertEqual(anonymous.post("/api/products/", data, format="json").status_code, 401)
        self.assertEqual(customer.post("/api/products/", data, format="json").status_code, 403)
        created = staff.post("/api/products/", data, format="json")
        self.assertEqual(created.status_code, 201)
        url = f"/api/products/{created.data['id']}/"
        self.assertEqual(customer.patch(url, {"stock": 3}, format="json").status_code, 403)
        self.assertEqual(customer.delete(url).status_code, 403)
        self.assertEqual(staff.patch(url, {"stock": 3}, format="json").status_code, 200)
        self.assertEqual(staff.delete(url).status_code, 204)

    def test_refresh_replaces_expired_access_and_revokes_old_refresh(self):
        from rest_framework_simplejwt.tokens import AccessToken

        client, tokens = self.log_in()
        access = AccessToken(tokens["access"])
        access.set_exp(from_time=timezone.now() - timedelta(minutes=1), lifetime=timedelta(0))
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(client.get("/api/orders/").status_code, 401)
        response = APIClient().post("/api/token/refresh/", {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(response.status_code, 200)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        self.assertEqual(client.get("/api/orders/").status_code, 200)
        repeated = APIClient().post("/api/token/refresh/", {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(repeated.status_code, 401)
