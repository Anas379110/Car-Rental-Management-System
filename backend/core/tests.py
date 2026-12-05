from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient


class CoreTests(TestCase):
    def test_health_is_public(self):
        resp = APIClient().get("/api/v1/health/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "ok")
        self.assertEqual(resp.json()["service"], "carrental-api")

    def test_jwt_token_flow(self):
        get_user_model().objects.create_superuser("jwt-admin", "a@example.com", "pass12345")
        client = APIClient()
        resp = client.post("/api/v1/auth/token/", {"username": "jwt-admin", "password": "pass12345"}, format="json")
        self.assertEqual(resp.status_code, 200, resp.content)
        token = resp.json()["access"]
        authed = APIClient()
        authed.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(authed.get("/api/v1/reports/dashboard").status_code, 200)

    def test_business_endpoints_require_auth(self):
        client = APIClient()
        for url in [
            "/api/v1/branches",
            "/api/v1/vehicles",
            "/api/v1/customers",
            "/api/v1/bookings",
            "/api/v1/reports/dashboard",
            "/api/v1/reports/revenue.csv",
            "/api/v1/reports/fleet.csv",
        ]:
            resp = client.get(url)
            self.assertEqual(resp.status_code, 401, f"{url} should require auth, got {resp.status_code}")

    def test_seed_data_command(self):
        from django.core.management import call_command

        call_command("seed_data")
        from fleet.models import Branch, Vehicle
        from customers.models import Customer
        from bookings.models import Booking, Payment

        self.assertEqual(Branch.objects.count(), 2)
        self.assertEqual(Vehicle.objects.count(), 8)
        self.assertEqual(Customer.objects.count(), 5)
        self.assertEqual(Booking.objects.count(), 10)
        self.assertEqual(Booking.objects.filter(status="completed").count(), 6)
        self.assertEqual(Booking.objects.filter(status="active").count(), 2)
        self.assertEqual(Booking.objects.filter(status="reserved").count(), 2)
        self.assertEqual(Payment.objects.count(), 8)
        # vehicle with a rental covering today syncs to rented
        self.assertEqual(Vehicle.objects.get(plate_number="DAM-5002").status, "rented")
        self.assertEqual(Vehicle.objects.get(plate_number="ALP-7020").status, "rented")
        # idempotent
        call_command("seed_data")
        self.assertEqual(Branch.objects.count(), 2)
        self.assertEqual(Booking.objects.count(), 10)
