from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from customers.models import Customer
from fleet.models import Branch, Vehicle
from .models import Booking, Payment


class BookingTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        self.client = APIClient()
        token = self.client.post("/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json").json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.today = timezone.now().date()
        self.branch = Branch.objects.create(name="Main Branch")
        self.other_branch = Branch.objects.create(name="Other Branch")
        self.vehicle = Vehicle.objects.create(branch=self.branch, plate_number="B-1", daily_rate=Decimal("30.00"))
        self.customer = Customer.objects.create(branch=self.branch, full_name="Renter", national_id="N-1", driver_license_no="DL-1")

    def _payload(self, **over):
        data = {
            "branch": self.branch.id, "vehicle": self.vehicle.id, "customer": self.customer.id,
            "start_date": str(self.today + timedelta(days=1)), "end_date": str(self.today + timedelta(days=4)),
        }
        data.update(over)
        return data

    def test_booking_create_computes_total(self):
        resp = self.client.post("/api/v1/bookings", self._payload(), format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        body = resp.json()
        self.assertEqual(body["rental_days"], 3)
        self.assertEqual(Decimal(str(body["total_amount"])), Decimal("90.00"))
        self.assertEqual(body["daily_rate"], "30.00")

    def test_end_before_start_rejected(self):
        resp = self.client.post("/api/v1/bookings", self._payload(end_date=str(self.today)), format="json")
        self.assertEqual(resp.status_code, 400)

    def test_overlap_rejected(self):
        Booking.objects.create(
            branch=self.branch, vehicle=self.vehicle, customer=self.customer,
            start_date=self.today + timedelta(days=1), end_date=self.today + timedelta(days=5), status="reserved",
        )
        resp = self.client.post("/api/v1/bookings", self._payload(
            start_date=str(self.today + timedelta(days=3)), end_date=str(self.today + timedelta(days=6))), format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("vehicle", resp.json())

    def test_back_to_back_allowed(self):
        Booking.objects.create(
            branch=self.branch, vehicle=self.vehicle, customer=self.customer,
            start_date=self.today + timedelta(days=1), end_date=self.today + timedelta(days=4), status="reserved",
        )
        resp = self.client.post("/api/v1/bookings", self._payload(
            start_date=str(self.today + timedelta(days=4)), end_date=str(self.today + timedelta(days=6))), format="json")
        self.assertEqual(resp.status_code, 201, resp.content)

    def test_cancelled_booking_frees_vehicle(self):
        Booking.objects.create(
            branch=self.branch, vehicle=self.vehicle, customer=self.customer,
            start_date=self.today + timedelta(days=1), end_date=self.today + timedelta(days=5), status="cancelled",
        )
        resp = self.client.post("/api/v1/bookings", self._payload(
            start_date=str(self.today + timedelta(days=2)), end_date=str(self.today + timedelta(days=4))), format="json")
        self.assertEqual(resp.status_code, 201, resp.content)

    def test_blacklisted_customer_rejected(self):
        self.customer.status = "blacklisted"
        self.customer.save()
        resp = self.client.post("/api/v1/bookings", self._payload(), format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("customer", resp.json())

    def test_maintenance_vehicle_rejected(self):
        self.vehicle.status = "maintenance"
        self.vehicle.save()
        resp = self.client.post("/api/v1/bookings", self._payload(), format="json")
        self.assertEqual(resp.status_code, 400)

    def test_cross_branch_vehicle_rejected(self):
        other_vehicle = Vehicle.objects.create(branch=self.other_branch, plate_number="B-2", daily_rate=10)
        resp = self.client.post("/api/v1/bookings", self._payload(vehicle=other_vehicle.id), format="json")
        self.assertEqual(resp.status_code, 400)

    def test_vehicle_status_syncs(self):
        Booking.objects.create(
            branch=self.branch, vehicle=self.vehicle, customer=self.customer,
            start_date=self.today - timedelta(days=1), end_date=self.today + timedelta(days=2), status="active",
        )
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.status, "rented")

    def test_payment_flow_and_balance(self):
        booking = Booking.objects.create(
            branch=self.branch, vehicle=self.vehicle, customer=self.customer,
            start_date=self.today, end_date=self.today + timedelta(days=2), status="active",
        )
        resp = self.client.post(f"/api/v1/bookings/{booking.id}/payments", {"amount": "30.00", "method": "cash"}, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        detail = self.client.get(f"/api/v1/bookings/{booking.id}").json()
        self.assertEqual(Decimal(str(detail["paid_amount"])), Decimal("30.00"))
        self.assertEqual(Decimal(str(detail["total_amount"])), Decimal("60.00"))
        self.assertEqual(len(detail["payments"]), 1)

    def test_negative_payment_rejected(self):
        booking = Booking.objects.create(
            branch=self.branch, vehicle=self.vehicle, customer=self.customer,
            start_date=self.today, end_date=self.today + timedelta(days=2), status="active",
        )
        resp = self.client.post(f"/api/v1/bookings/{booking.id}/payments", {"amount": "-5"}, format="json")
        self.assertEqual(resp.status_code, 400)

    def test_status_filter(self):
        Booking.objects.create(branch=self.branch, vehicle=self.vehicle, customer=self.customer,
                               start_date=self.today, end_date=self.today + timedelta(days=1), status="active")
        self.assertEqual(self.client.get("/api/v1/bookings?status=active").json()["count"], 1)
        self.assertEqual(self.client.get("/api/v1/bookings?status=completed").json()["count"], 0)
