from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Branch, Vehicle


class FleetTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        self.client = APIClient()
        token = self.client.post("/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json").json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.branch = Branch.objects.create(name="Main Branch", city="Damascus")

    def test_branch_create_and_list(self):
        resp = self.client.post("/api/v1/branches", {"name": "Second Branch", "city": "Aleppo"}, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        resp = self.client.get("/api/v1/branches")
        self.assertEqual(resp.json()["count"], 2)

    def test_branch_search(self):
        resp = self.client.get("/api/v1/branches?search=Aleppo")
        self.assertEqual(resp.json()["count"], 0)
        Branch.objects.create(name="Aleppo Office", city="Aleppo")
        resp = self.client.get("/api/v1/branches?search=Aleppo")
        self.assertEqual(resp.json()["count"], 1)

    def test_vehicle_create(self):
        resp = self.client.post("/api/v1/vehicles", {
            "branch": self.branch.id, "plate_number": "TST-1", "make": "Kia", "model": "Rio",
            "year": 2022, "category": "economy", "daily_rate": "25.00",
        }, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.json()["status"], "available")
        self.assertEqual(resp.json()["branch_name"], "Main Branch")

    def test_vehicle_plate_unique(self):
        Vehicle.objects.create(branch=self.branch, plate_number="TST-9", daily_rate=10)
        resp = self.client.post("/api/v1/vehicles", {"branch": self.branch.id, "plate_number": "TST-9", "daily_rate": "10"}, format="json")
        self.assertEqual(resp.status_code, 400)

    def test_vehicle_filters(self):
        Vehicle.objects.create(branch=self.branch, plate_number="V-1", category="suv", daily_rate=50)
        Vehicle.objects.create(branch=self.branch, plate_number="V-2", category="economy", status="maintenance", daily_rate=20)
        self.assertEqual(self.client.get("/api/v1/vehicles?status=maintenance").json()["count"], 1)
        self.assertEqual(self.client.get("/api/v1/vehicles?category=suv").json()["count"], 1)
        self.assertEqual(self.client.get("/api/v1/vehicles?branch=%s" % self.branch.id).json()["count"], 2)
