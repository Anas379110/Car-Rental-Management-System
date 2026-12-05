from django.urls import path

from .views import DashboardView, FleetCsvView, RevenueCsvView

urlpatterns = [
    path("reports/dashboard", DashboardView.as_view(), name="reports-dashboard"),
    path("reports/revenue.csv", RevenueCsvView.as_view(), name="reports-revenue-csv"),
    path("reports/fleet.csv", FleetCsvView.as_view(), name="reports-fleet-csv"),
]
