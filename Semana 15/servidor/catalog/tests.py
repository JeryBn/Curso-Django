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
