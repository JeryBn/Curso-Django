from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from catalog.models import Category, Product
from orders.models import Order
from django.test import TestCase


class OrderTests(TestCase):
    login_url = "/api/login/"
    scheme = "Token"
    token_field = "token"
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
