from rest_framework import generics

from .models import Booking, Payment
from .serializers import BookingSerializer, PaymentSerializer


class BookingListCreateView(generics.ListCreateAPIView):
    queryset = Booking.objects.select_related("branch", "vehicle", "customer").prefetch_related("payments")
    serializer_class = BookingSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        p = self.request.query_params
        if p.get("branch"):
            qs = qs.filter(branch_id=p["branch"])
        if p.get("vehicle"):
            qs = qs.filter(vehicle_id=p["vehicle"])
        if p.get("customer"):
            qs = qs.filter(customer_id=p["customer"])
        if p.get("status"):
            qs = qs.filter(status=p["status"])
        if p.get("from"):
            qs = qs.filter(end_date__gt=p["from"])
        if p.get("to"):
            qs = qs.filter(start_date__lt=p["to"])
        return qs


class BookingDetailView(generics.RetrieveUpdateAPIView):
    queryset = Booking.objects.select_related("branch", "vehicle", "customer").prefetch_related("payments")
    serializer_class = BookingSerializer


class BookingPaymentListCreateView(generics.ListCreateAPIView):
    serializer_class = PaymentSerializer

    def get_queryset(self):
        return Payment.objects.filter(booking_id=self.kwargs["booking_id"])

    def perform_create(self, serializer):
        serializer.save(booking_id=self.kwargs["booking_id"])
