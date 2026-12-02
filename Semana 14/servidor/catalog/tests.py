from django.test import TestCase
from rest_framework.test import APIClient

from catalog.models import Category, Product


class CatalogTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.group = Category.objects.create(name="Audio", description="Sound")
        self.other = Category.objects.create(name="Power")
        Product.objects.create(name="Headphones", price="109.00", stock=1, category=self.group)
        Product.objects.create(name="Charger", price="69.00", stock=10, category=self.other)

    def test_nested_category_and_filter(self):
        response = self.client.get("/api/products/", {"category": self.group.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["category"]["description"], "Sound")
        self.assertEqual(response.data[0]["name"], "Headphones")

    def test_catalog_crud(self):
        response = self.client.post("/api/products/", {
            "name": "USB Cable", "price": "19.00", "stock": 2, "category_id": self.group.pk,
        }, format="json")
        self.assertEqual(response.status_code, 201)
        url = f"/api/products/{response.data['id']}/"
        response = self.client.patch(url, {"price": "21.00"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["price"], "21.00")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)
