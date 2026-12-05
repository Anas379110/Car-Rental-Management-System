from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from bookings.models import Booking, Payment
from customers.models import Customer
from fleet.models import Branch, Vehicle


class ReportTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        self.client = APIClient()
        token = self.client.post("/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json").json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.today = timezone.now().date()
        self.branch = Branch.objects.create(name="Main Branch")
        self.v1 = Vehicle.objects.create(branch=self.branch, plate_number="R-1", daily_rate=Decimal("30.00"))
        self.v2 = Vehicle.objects.create(branch=self.branch, plate_number="R-2", daily_rate=Decimal("40.00"))
        self.v3 = Vehicle.objects.create(branch=self.branch, plate_number="R-3", daily_rate=Decimal("20.00"), status="maintenance")
        self.c1 = Customer.objects.create(branch=self.branch, full_name="Renter", national_id="N-1", driver_license_no="DL-1")
        self.active = Booking.objects.create(
            branch=self.branch, vehicle=self.v1, customer=self.c1,
            start_date=self.today - timedelta(days=1), end_date=self.today + timedelta(days=2), status="active",
        )
        Payment.objects.create(booking=self.active, amount=Decimal("45.00"), paid_on=self.today, method="cash")

    def test_dashboard_payload(self):
        body = self.client.get("/api/v1/reports/dashboard").json()
        self.assertEqual(body["vehicles_total"], 3)
        self.assertEqual(body["vehicles_by_status"]["maintenance"], 1)
        self.assertEqual(body["vehicles_by_status"]["rented"], 1)
        self.assertEqual(body["customers_total"], 1)
        self.assertEqual(body["bookings_active_now"], 1)
        self.assertEqual(Decimal(body["revenue_this_month"]), Decimal("45.00"))
        self.assertEqual(Decimal(body["outstanding_balance"]), Decimal("45.00"))
        self.assertEqual(body["utilization_rate"], 50.0)

    def test_dashboard_branch_scope(self):
        other = Branch.objects.create(name="Other")
        Vehicle.objects.create(branch=other, plate_number="R-9", daily_rate=10)
        body = self.client.get(f"/api/v1/reports/dashboard?branch={other.id}").json()
        self.assertEqual(body["vehicles_total"], 1)
        self.assertEqual(body["bookings_total"], 0)

    def test_revenue_csv(self):
        resp = self.client.get("/api/v1/reports/revenue.csv")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp["Content-Type"], "text/csv")
        text = resp.content.decode()
        self.assertIn("payment_id", text)
        self.assertIn("45.00", text)

    def test_fleet_csv(self):
        resp = self.client.get("/api/v1/reports/fleet.csv")
        self.assertEqual(resp.status_code, 200)
        text = resp.content.decode()
        self.assertIn("R-1", text)
        self.assertIn("plate_number", text)
