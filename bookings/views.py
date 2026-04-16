from datetime import date as date_type

from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from businesses.models import Business
from users.permissions import IsBusinessAdmin
from .models import Booking
from .serializers import BookingSerializer, CreateBookingSerializer
from .services import get_available_slots


# ─── Admin Endpoints ──────────────────────────────────────────────────────────

class BookingListView(APIView):
    """GET /api/bookings/ — جميع حجوزات المنشأة."""
    permission_classes = [IsBusinessAdmin]

    @extend_schema(tags=["Bookings"], responses=BookingSerializer(many=True), summary="قائمة الحجوزات", operation_id="booking_list")
    def get(self, request):
        bookings = Booking.objects.filter(
            business=request.user.business
        ).select_related("customer", "service", "staff__user").order_by("-created_at")
        return Response(BookingSerializer(bookings, many=True).data)


class BookingCancelView(APIView):
    """POST /api/bookings/{id}/cancel/ — إلغاء حجز من طرف المنشأة."""
    permission_classes = [IsBusinessAdmin]

    @extend_schema(tags=["Bookings"], request=None, responses=BookingSerializer, summary="إلغاء حجز (المنشأة)", operation_id="booking_cancel")
    def post(self, request, pk):
        try:
            booking = Booking.objects.get(pk=pk, business=request.user.business)
        except Booking.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        if booking.status != Booking.Status.CONFIRMED:
            return Response(
                {"detail": "Only confirmed bookings can be cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status"])
        return Response(BookingSerializer(booking).data)


# ─── Public Endpoints ─────────────────────────────────────────────────────────

class PublicServiceListView(APIView):
    """GET /api/public/{business_id}/services/ — الخدمات النشطة (بدون مصادقة)."""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Public"],
        summary="الخدمات النشطة للمنشأة",
        operation_id="public_service_list",
        responses={200: inline_serializer("ServiceListResponse", fields={
            "id": serializers.IntegerField(),
            "name": serializers.CharField(),
            "duration_minutes": serializers.IntegerField(),
            "price": serializers.DecimalField(max_digits=10, decimal_places=2),
            "is_active": serializers.BooleanField(),
        }, many=True)},
    )
    def get(self, request, business_id):
        try:
            business = Business.objects.get(pk=business_id)
        except Business.DoesNotExist:
            return Response({"detail": "Business not found."}, status=status.HTTP_404_NOT_FOUND)

        from services.models import Service
        from services.serializers import ServiceSerializer
        services = Service.objects.filter(business=business, is_active=True)
        return Response(ServiceSerializer(services, many=True).data)


class PublicStaffListView(APIView):
    """
    GET /api/public/{business_id}/staff?service_id=
    — الموظفون النشطون المرتبطون بخدمة معينة (بدون مصادقة).
    """
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Public"],
        summary="الموظفون المتاحون للخدمة",
        operation_id="public_staff_list",
        parameters=[OpenApiParameter("service_id", OpenApiTypes.INT, required=True)],
        responses={200: inline_serializer("StaffListResponse", fields={
            "id": serializers.IntegerField(),
            "email": serializers.EmailField(),
        }, many=True)},
    )
    def get(self, request, business_id):
        try:
            business = Business.objects.get(pk=business_id)
        except Business.DoesNotExist:
            return Response({"detail": "Business not found."}, status=status.HTTP_404_NOT_FOUND)

        service_id = request.query_params.get("service_id")
        if not service_id:
            return Response(
                {"detail": "service_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from services.models import Service
        from staff.models import Staff
        try:
            service = Service.objects.get(id=service_id, business=business, is_active=True)
        except Service.DoesNotExist:
            return Response({"detail": "Service not found."}, status=status.HTTP_404_NOT_FOUND)

        staff_qs = Staff.objects.filter(
            business=business,
            is_active=True,
            staff_services__service=service,
        ).select_related("user")

        data = [{"id": s.id, "email": s.user.email} for s in staff_qs]
        return Response(data)


class PublicAvailableSlotsView(APIView):
    """
    GET /api/public/{business_id}/slots/?service_id=&staff_id=&date=YYYY-MM-DD
    — الأوقات المتاحة للحجز.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Public"],
        summary="الأوقات المتاحة للحجز",
        operation_id="public_available_slots",
        parameters=[
            OpenApiParameter("service_id", OpenApiTypes.INT, required=True),
            OpenApiParameter("staff_id", OpenApiTypes.INT, required=True),
            OpenApiParameter("date", OpenApiTypes.DATE, required=True, description="YYYY-MM-DD"),
        ],
        responses={200: inline_serializer("AvailableSlotsResponse", fields={
            "date": serializers.DateField(),
            "slots": serializers.ListField(child=serializers.TimeField()),
        })},
    )
    def get(self, request, business_id):
        try:
            business = Business.objects.get(pk=business_id)
        except Business.DoesNotExist:
            return Response({"detail": "Business not found."}, status=status.HTTP_404_NOT_FOUND)

        service_id = request.query_params.get("service_id")
        staff_id = request.query_params.get("staff_id")
        date_str = request.query_params.get("date")

        if not all([service_id, staff_id, date_str]):
            return Response(
                {"detail": "service_id, staff_id, and date are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            requested_date = date_type.fromisoformat(date_str)
        except ValueError:
            return Response({"detail": "Invalid date format. Use YYYY-MM-DD."}, status=status.HTTP_400_BAD_REQUEST)

        from services.models import Service
        from staff.models import Staff
        try:
            service = Service.objects.get(id=service_id, business=business, is_active=True)
            staff = Staff.objects.get(id=staff_id, business=business, is_active=True)
        except (Service.DoesNotExist, Staff.DoesNotExist):
            return Response({"detail": "Service or Staff not found."}, status=status.HTTP_404_NOT_FOUND)

        slots = get_available_slots(staff, service, requested_date)
        return Response({"date": date_str, "slots": slots})


class PublicCreateBookingView(APIView):
    """POST /api/public/{business_id}/bookings/ — إنشاء حجز بدون حساب (Guest)."""
    permission_classes = [AllowAny]

    @extend_schema(tags=["Public"], request=CreateBookingSerializer, responses={201: BookingSerializer}, summary="إنشاء حجز جديد (Guest)", operation_id="public_booking_create")
    def post(self, request, business_id):
        try:
            business = Business.objects.get(pk=business_id)
        except Business.DoesNotExist:
            return Response({"detail": "Business not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = CreateBookingSerializer(
            data=request.data,
            context={"business": business},
        )
        if serializer.is_valid():
            booking = serializer.save()
            return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PublicCancelBookingView(APIView):
    """POST /api/public/bookings/{reference_code}/cancel/ — إلغاء حجز من طرف العميل."""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Public"],
        summary="إلغاء حجز (العميل)",
        operation_id="public_booking_cancel",
        request=None,
        responses={200: inline_serializer("CancelBookingResponse", fields={
            "detail": serializers.CharField(),
            "reference_code": serializers.CharField(),
        })},
    )
    def post(self, request, reference_code):
        try:
            booking = Booking.objects.get(reference_code=reference_code.upper())
        except Booking.DoesNotExist:
            return Response({"detail": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)

        if booking.status != Booking.Status.CONFIRMED:
            return Response(
                {"detail": "Only confirmed bookings can be cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status"])
        return Response({"detail": "Booking cancelled.", "reference_code": booking.reference_code})
