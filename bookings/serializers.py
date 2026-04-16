from datetime import timedelta

from rest_framework import serializers

from .models import Booking, Customer


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ("id", "name", "email", "phone")
        read_only_fields = ("id",)


class BookingSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    service_name = serializers.CharField(source="service.name", read_only=True)
    staff_email = serializers.EmailField(source="staff.user.email", read_only=True)

    class Meta:
        model = Booking
        fields = (
            "id", "reference_code", "business",
            "service", "service_name",
            "staff", "staff_email",
            "customer",
            "start_datetime", "end_datetime",
            "status", "created_at",
        )
        read_only_fields = ("id", "reference_code", "created_at")


class CreateBookingSerializer(serializers.Serializer):
    """
    إنشاء حجز جديد من العميل (Guest Booking) — بدون حساب.
    يتحقق من: نشاط الخدمة، نشاط الموظف، ربط الموظف بالخدمة، ومنع التضارب.
    """
    # Customer info
    customer_name = serializers.CharField(max_length=255)
    customer_email = serializers.EmailField()
    customer_phone = serializers.CharField(max_length=50, required=False, allow_blank=True)

    # Booking info
    service_id = serializers.IntegerField()
    staff_id = serializers.IntegerField()
    start_datetime = serializers.DateTimeField()

    def validate(self, attrs):
        from services.models import Service
        from staff.models import Staff, StaffService

        business = self.context.get("business")

        # Validate service belongs to this business and is active
        try:
            service = Service.objects.get(id=attrs["service_id"], business=business, is_active=True)
        except Service.DoesNotExist:
            raise serializers.ValidationError({"service_id": "Service not found or inactive."})

        # Validate staff belongs to this business and is active
        try:
            staff = Staff.objects.get(id=attrs["staff_id"], business=business, is_active=True)
        except Staff.DoesNotExist:
            raise serializers.ValidationError({"staff_id": "Staff not found or inactive."})

        # Validate staff is linked to the requested service (DATABASE_DESIGN constraint #9)
        if not StaffService.objects.filter(staff=staff, service=service).exists():
            raise serializers.ValidationError(
                {"staff_id": "This staff member does not provide the requested service."}
            )

        # Calculate end_datetime from service duration (DATABASE_DESIGN constraint #2)
        end_datetime = attrs["start_datetime"] + timedelta(minutes=service.duration_minutes)

        attrs["_service"] = service
        attrs["_staff"] = staff
        attrs["_end_datetime"] = end_datetime
        return attrs

    def create(self, validated_data):
        from django.core.exceptions import ValidationError as DjangoValidationError

        business = self.context["business"]

        # Get or create customer by email (DATABASE_DESIGN: Customer يُعاد استخدامه إذا تكرر نفس البريد)
        customer, _ = Customer.objects.get_or_create(
            email=validated_data["customer_email"],
            defaults={
                "name": validated_data["customer_name"],
                "phone": validated_data.get("customer_phone", ""),
            },
        )

        booking = Booking(
            business=business,
            service=validated_data["_service"],
            staff=validated_data["_staff"],
            customer=customer,
            start_datetime=validated_data["start_datetime"],
            end_datetime=validated_data["_end_datetime"],
        )

        try:
            booking.full_clean()
        except DjangoValidationError as e:
            raise serializers.ValidationError(e.message_dict)

        booking.save()
        return booking
