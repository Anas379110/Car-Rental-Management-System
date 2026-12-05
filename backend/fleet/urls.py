from django.urls import path

from .views import BranchDetailView, BranchListCreateView, VehicleDetailView, VehicleListCreateView

urlpatterns = [
    path("branches", BranchListCreateView.as_view(), name="branch-list"),
    path("branches/<int:pk>", BranchDetailView.as_view(), name="branch-detail"),
    path("vehicles", VehicleListCreateView.as_view(), name="vehicle-list"),
    path("vehicles/<int:pk>", VehicleDetailView.as_view(), name="vehicle-detail"),
]
