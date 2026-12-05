"""Deterministic sample data: branches, vehicles, customers, bookings, payments."""
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from bookings.models import Booking, Payment
from customers.models import Customer
from fleet.models import Branch, Vehicle


class Command(BaseCommand):
    help = "Seed deterministic sample data for the car rental system."

    def handle(self, *args, **options):
        if Branch.objects.exists():
            self.stdout.write("Data already seeded; skipping.")
            return

        today = timezone.now().date()
        b1 = Branch.objects.create(name="City Car Rental - Damascus", city="Damascus", phone="+963 11 555 2001")
        b2 = Branch.objects.create(name="City Car Rental - Aleppo", city="Aleppo", phone="+963 21 555 2002")

        vehicles = [
            Vehicle.objects.create(branch=b1, plate_number="DAM-5001", make="Kia", model="Rio", year=2022, category="economy", transmission="manual", daily_rate=Decimal("25.00")),
            Vehicle.objects.create(branch=b1, plate_number="DAM-5002", make="Hyundai", model="Accent", year=2023, category="economy", transmission="automatic", daily_rate=Decimal("28.00")),
            Vehicle.objects.create(branch=b1, plate_number="DAM-5010", make="Toyota", model="Corolla", year=2022, category="compact", transmission="automatic", daily_rate=Decimal("35.00")),
            Vehicle.objects.create(branch=b1, plate_number="DAM-5020", make="Hyundai", model="Tucson", year=2023, category="suv", transmission="automatic", daily_rate=Decimal("55.00")),
            Vehicle.objects.create(branch=b1, plate_number="DAM-5030", make="Mercedes", model="E200", year=2021, category="luxury", transmission="automatic", daily_rate=Decimal("90.00"), status="maintenance"),
            Vehicle.objects.create(branch=b2, plate_number="ALP-7001", make="Kia", model="Rio", year=2021, category="economy", transmission="manual", daily_rate=Decimal("23.00")),
            Vehicle.objects.create(branch=b2, plate_number="ALP-7010", make="Toyota", model="Camry", year=2022, category="compact", transmission="automatic", daily_rate=Decimal("45.00")),
            Vehicle.objects.create(branch=b2, plate_number="ALP-7020", make="Hyundai", model="H1", year=2020, category="van", transmission="manual", seats=9, daily_rate=Decimal("60.00")),
        ]

        customers = [
            Customer.objects.create(branch=b1, full_name="Ahmad Hariri", phone="+963 99 555 2201", national_id="CR-0001", driver_license_no="DL-10001"),
            Customer.objects.create(branch=b1, full_name="Maya Akkad", phone="+963 99 555 2202", national_id="CR-0002", driver_license_no="DL-10002"),
            Customer.objects.create(branch=b1, full_name="Hassan Darwish", phone="+963 99 555 2203", national_id="CR-0003", driver_license_no="DL-10003"),
            Customer.objects.create(branch=b1, full_name="Sara Bitar", phone="+963 99 555 2204", national_id="CR-0004", driver_license_no="DL-10004", status="blacklisted", notes="Unpaid damage claim"),
            Customer.objects.create(branch=b2, full_name="Yousef Najjar", phone="+963 99 555 2205", national_id="CR-0005", driver_license_no="DL-10005"),
        ]

        # 6 completed rentals in the current month, fully paid
        completed_specs = [
            (vehicles[0], customers[0], 25, 3), (vehicles[1], customers[1], 22, 2),
            (vehicles[2], customers[2], 18, 4), (vehicles[3], customers[0], 14, 2),
            (vehicles[5], customers[4], 10, 5), (vehicles[6], customers[4], 6, 3),
        ]
        for vehicle, customer, days_ago, length in completed_specs:
            start = today - timedelta(days=days_ago)
            booking = Booking.objects.create(
                branch=vehicle.branch, vehicle=vehicle, customer=customer,
                start_date=start, end_date=start + timedelta(days=length), status="completed",
            )
            Payment.objects.create(booking=booking, amount=booking.total_amount, paid_on=booking.end_date, method="cash")

        # 2 rentals covering today (vehicle status syncs to rented), partially paid
        for vehicle, customer, length in [(vehicles[1], customers[0], 7), (vehicles[7], customers[4], 10)]:
            start = today - timedelta(days=1)
            booking = Booking.objects.create(
                branch=vehicle.branch, vehicle=vehicle, customer=customer,
                start_date=start, end_date=start + timedelta(days=length), status="active",
            )
            Payment.objects.create(booking=booking, amount=booking.daily_rate, paid_on=start, method="card")

        # 2 upcoming reservations, unpaid
        Booking.objects.create(
            branch=b1, vehicle=vehicles[0], customer=customers[1],
            start_date=today + timedelta(days=3), end_date=today + timedelta(days=6), status="reserved",
        )
        Booking.objects.create(
            branch=b2, vehicle=vehicles[5], customer=customers[4],
            start_date=today + timedelta(days=2), end_date=today + timedelta(days=5), status="reserved",
        )

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {Branch.objects.count()} branches, {Vehicle.objects.count()} vehicles, "
            f"{Customer.objects.count()} customers, {Booking.objects.count()} bookings, "
            f"{Payment.objects.count()} payments."
        ))
