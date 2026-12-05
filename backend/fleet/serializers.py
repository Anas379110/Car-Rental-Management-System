from rest_framework import serializers

from .models import Branch, Vehicle


class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Branch
        fields = ["id", "name", "city", "address", "phone", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]


class VehicleSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source="branch.name", read_only=True)

    class Meta:
        model = Vehicle
        fields = [
            "id", "branch", "branch_name", "plate_number", "make", "model", "year",
            "category", "transmission", "seats", "daily_rate", "status", "created_at",
        ]
        read_only_fields = ["id", "created_at"]
