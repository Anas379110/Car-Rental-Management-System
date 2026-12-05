import csv
from datetime import timedelta
from decimal import Decimal

from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from rest_framework.permissions import IsAdminUser
from rest_framework.views import APIView

from bookings.models import Booking, Payment
from customers.models import Customer
from fleet.models import Branch, Vehicle


class DashboardView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        branch_id = request.GET.get("branch")
        today = timezone.now().date()
        month_start = today.replace(day=1)

        def scoped(qs):
            return qs.filter(branch_id=branch_id) if branch_id else qs

        vehicles = scoped(Vehicle.objects.all())
        by_status = {}
        for key, _label in Vehicle.STATUS_CHOICES:
            by_status[key] = vehicles.filter(status=key).count()

        bookings = scoped(Booking.objects.all())
        payments = Payment.objects.filter(booking__in=bookings)
        revenue_month = sum(p.amount for p in payments.filter(paid_on__gte=month_start))
        revenue_total = sum(p.amount for p in payments)

        rentable = vehicles.exclude(status__in=["retired", "maintenance"]).count()
        active_now = bookings.filter(
            status__in=Booking.BLOCKING_STATUSES, start_date__lte=today, end_date__gt=today
        ).count()
        utilization = round(100.0 * active_now / rentable, 1) if rentable else 0.0

        outstanding = Decimal("0")
        for b in bookings.exclude(status="cancelled").prefetch_related("payments"):
            balance = b.total_amount - b.paid_amount
            if balance > 0:
                outstanding += balance

        return JsonResponse({
            "vehicles_total": vehicles.count(),
            "vehicles_by_status": by_status,
            "customers_total": scoped(Customer.objects.all()).count(),
            "customers_blacklisted": scoped(Customer.objects.filter(status="blacklisted")).count(),
            "bookings_total": bookings.count(),
            "bookings_active_now": active_now,
            "bookings_this_month": bookings.filter(start_date__gte=month_start).count(),
            "revenue_this_month": str(revenue_month),
            "revenue_total": str(revenue_total),
            "outstanding_balance": str(outstanding),
            "utilization_rate": utilization,
        })


class RevenueCsvView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        branch_id = request.GET.get("branch")
        qs = Payment.objects.select_related("booking", "booking__vehicle", "booking__customer", "booking__branch")
        if branch_id:
            qs = qs.filter(booking__branch_id=branch_id)
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="revenue.csv"'
        writer = csv.writer(resp)
        writer.writerow(["payment_id", "booking_id", "branch", "vehicle", "customer", "amount", "method", "paid_on"])
        for p in qs:
            writer.writerow([
                p.id, p.booking_id, p.booking.branch.name, p.booking.vehicle.plate_number,
                p.booking.customer.full_name, p.amount, p.method, p.paid_on,
            ])
        return resp


class FleetCsvView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        branch_id = request.GET.get("branch")
        qs = Vehicle.objects.select_related("branch")
        if branch_id:
            qs = qs.filter(branch_id=branch_id)
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="fleet.csv"'
        writer = csv.writer(resp)
        writer.writerow(["id", "branch", "plate_number", "make", "model", "year", "category", "daily_rate", "status"])
        for v in qs:
            writer.writerow([v.id, v.branch.name, v.plate_number, v.make, v.model, v.year or "", v.category, v.daily_rate, v.status])
        return resp
