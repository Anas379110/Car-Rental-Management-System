from django.urls import path

from .views import BookingDetailView, BookingListCreateView, BookingPaymentListCreateView

urlpatterns = [
    path("bookings", BookingListCreateView.as_view(), name="booking-list"),
    path("bookings/<int:pk>", BookingDetailView.as_view(), name="booking-detail"),
    path("bookings/<int:booking_id>/payments", BookingPaymentListCreateView.as_view(), name="booking-payments"),
]
