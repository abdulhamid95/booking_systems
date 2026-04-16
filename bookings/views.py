from datetime import date as date_type

from rest_framework import status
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

    def get(self, request):
        bookings = Booking.objects.filter(
            business=request.user.business
        ).select_related("customer", "service", "staff__user").order_by("-created_at")
        return Response(BookingSerializer(bookings, many=True).data)


class BookingCancelView(APIView):
    """POST /api/bookings/{id}/cancel/ — إلغاء حجز من طرف المنشأة."""
    permission_classes = [IsBusinessAdmin]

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

    def get(self, request, business_id):
        try:
            business = Business.objects.get(pk=business_id)
        except Business.DoesNotExist:
            return Response({"detail": "Business not found."}, status=status.HTTP_404_NOT_FOUND)

        from services.models import Service
        from services.serializers import ServiceSerializer
        services = Service.objects.filter(business=business, is_active=True)
        return Response(ServiceSerializer(services, many=True).data)


class PublicAvailableSlotsView(APIView):
    """
    GET /api/public/{business_id}/slots/?service_id=&staff_id=&date=YYYY-MM-DD
    — الأوقات المتاحة للحجز.
    """
    permission_classes = [AllowAny]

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
