from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from fleet.models import Branch
from .models import Customer


class CustomerTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        self.client = APIClient()
        token = self.client.post("/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json").json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.branch = Branch.objects.create(name="Main Branch")

    def _payload(self, **over):
        data = {"branch": self.branch.id, "full_name": "Test Customer", "national_id": "N-1", "driver_license_no": "DL-1"}
        data.update(over)
        return data

    def test_customer_create(self):
        resp = self.client.post("/api/v1/customers", self._payload(), format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.json()["status"], "active")

    def test_national_id_unique(self):
        Customer.objects.create(branch=self.branch, full_name="A", national_id="N-1", driver_license_no="DL-9")
        resp = self.client.post("/api/v1/customers", self._payload(), format="json")
        self.assertEqual(resp.status_code, 400)

    def test_license_no_unique(self):
        Customer.objects.create(branch=self.branch, full_name="A", national_id="N-9", driver_license_no="DL-1")
        resp = self.client.post("/api/v1/customers", self._payload(), format="json")
        self.assertEqual(resp.status_code, 400)

    def test_blacklist_filter_and_search(self):
        Customer.objects.create(branch=self.branch, full_name="Good One", national_id="N-1", driver_license_no="DL-1")
        Customer.objects.create(branch=self.branch, full_name="Bad One", national_id="N-2", driver_license_no="DL-2", status="blacklisted")
        self.assertEqual(self.client.get("/api/v1/customers?status=blacklisted").json()["count"], 1)
        self.assertEqual(self.client.get("/api/v1/customers?search=Bad").json()["count"], 1)
