from django.db import transaction
from rest_framework import serializers

from .models import Staff, StaffService, WorkingHours


class WorkingHoursSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkingHours
        fields = ("id", "day_of_week", "start_time", "end_time")
        read_only_fields = ("id",)

    def validate(self, attrs):
        if attrs["end_time"] <= attrs["start_time"]:
            raise serializers.ValidationError("end_time must be after start_time.")
        return attrs


class StaffServiceSerializer(serializers.ModelSerializer):
    service_id = serializers.IntegerField(source="service.id", read_only=True)
    service_name = serializers.CharField(source="service.name", read_only=True)

    class Meta:
        model = StaffService
        fields = ("id", "service_id", "service_name")
        read_only_fields = ("id",)


class StaffSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    working_hours = WorkingHoursSerializer(many=True, read_only=True)
    services = StaffServiceSerializer(source="staff_services", many=True, read_only=True)

    class Meta:
        model = Staff
        fields = ("id", "email", "is_active", "created_at", "working_hours", "services")
        read_only_fields = ("id", "email", "created_at")


class CreateStaffSerializer(serializers.Serializer):
    """
    إنشاء موظف جديد: ينشئ User(staff) + Staff Profile مرتبطَين بنفس المنشأة.
    """
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)

    def validate_email(self, value):
        from users.models import User
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        from users.models import User

        business = self.context["business"]

        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            role=User.Role.STAFF,
            business=business,
        )
        staff = Staff.objects.create(user=user, business=business)
        return staff
