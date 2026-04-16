from drf_spectacular.utils import extend_schema, inline_serializer, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.permissions import IsBusinessAdmin
from .models import Staff, StaffService, WorkingHours
from .serializers import (
    CreateStaffSerializer,
    StaffSerializer,
    WorkingHoursSerializer,
)


class StaffListCreateView(APIView):
    """
    GET  /api/staff/  — قائمة موظفي المنشأة
    POST /api/staff/  — إضافة موظف جديد
    """
    permission_classes = [IsBusinessAdmin]

    @extend_schema(tags=["Staff"], responses=StaffSerializer(many=True), summary="قائمة الموظفين", operation_id="staff_list")
    def get(self, request):
        staff = Staff.objects.filter(
            business=request.user.business
        ).select_related("user").prefetch_related("working_hours", "staff_services__service")
        return Response(StaffSerializer(staff, many=True).data)

    @extend_schema(tags=["Staff"], request=CreateStaffSerializer, responses={201: StaffSerializer}, summary="إضافة موظف", operation_id="staff_create")
    def post(self, request):
        serializer = CreateStaffSerializer(
            data=request.data,
            context={"business": request.user.business},
        )
        if serializer.is_valid():
            staff = serializer.save()
            return Response(StaffSerializer(staff).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class StaffDetailView(APIView):
    """
    PATCH /api/staff/{id} — تحديث حالة الموظف (is_active فقط)
    """
    permission_classes = [IsBusinessAdmin]

    def _get_staff(self, pk, business):
        try:
            return Staff.objects.get(pk=pk, business=business)
        except Staff.DoesNotExist:
            return None

    @extend_schema(
        tags=["Staff"],
        summary="تعطيل أو تفعيل موظف",
        operation_id="staff_update",
        request=inline_serializer("StaffStatusUpdate", fields={"is_active": serializers.BooleanField()}),
        responses=StaffSerializer,
    )
    def patch(self, request, pk):
        staff = self._get_staff(pk, request.user.business)
        if not staff:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        is_active = request.data.get("is_active")
        if is_active is None:
            return Response(
                {"detail": "is_active field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not isinstance(is_active, bool):
            return Response(
                {"detail": "is_active must be a boolean."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        staff.is_active = is_active
        staff.save(update_fields=["is_active"])
        return Response(StaffSerializer(staff).data)


class StaffServiceView(APIView):
    """
    POST   /api/staff/{id}/services/             — ربط موظف بخدمة
    DELETE /api/staff/{id}/services/{service_id}/ — إلغاء ربط الموظف بالخدمة
    """
    permission_classes = [IsBusinessAdmin]

    def _get_staff(self, pk, business):
        try:
            return Staff.objects.get(pk=pk, business=business)
        except Staff.DoesNotExist:
            return None

    @extend_schema(
        tags=["Staff"],
        summary="ربط موظف بخدمة",
        operation_id="staff_service_link",
        request=inline_serializer("StaffServiceLinkRequest", fields={"service_id": serializers.IntegerField()}),
        responses={201: inline_serializer("DetailResponse", fields={"detail": serializers.CharField()})},
    )
    def post(self, request, pk):
        from services.models import Service

        staff = self._get_staff(pk, request.user.business)
        if not staff:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        service_id = request.data.get("service_id")
        try:
            service = Service.objects.get(id=service_id, business=request.user.business)
        except Service.DoesNotExist:
            return Response({"detail": "Service not found."}, status=status.HTTP_404_NOT_FOUND)

        _, created = StaffService.objects.get_or_create(staff=staff, service=service)
        if not created:
            return Response({"detail": "Already linked."}, status=status.HTTP_200_OK)
        return Response({"detail": "Service linked."}, status=status.HTTP_201_CREATED)

    @extend_schema(
        tags=["Staff"],
        summary="إلغاء ربط موظف بخدمة",
        operation_id="staff_service_unlink",
        responses={204: None},
    )
    def delete(self, request, pk, service_id):
        staff = self._get_staff(pk, request.user.business)
        if not staff:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        deleted, _ = StaffService.objects.filter(staff=staff, service_id=service_id).delete()
        if not deleted:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class WorkingHoursView(APIView):
    """
    PUT    /api/staff/{id}/working-hours/              — إنشاء أو تحديث يوم عمل
    DELETE /api/staff/{id}/working-hours/{day_of_week} — حذف يوم عمل (0=الاثنين … 6=الأحد)
    """
    permission_classes = [IsBusinessAdmin]

    def _get_staff(self, pk, business):
        try:
            return Staff.objects.get(pk=pk, business=business)
        except Staff.DoesNotExist:
            return None

    @extend_schema(tags=["Staff"], request=WorkingHoursSerializer, responses=WorkingHoursSerializer, summary="تحديد يوم عمل", operation_id="staff_working_hours_set")
    def put(self, request, pk):
        staff = self._get_staff(pk, request.user.business)
        if not staff:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = WorkingHoursSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        day = serializer.validated_data["day_of_week"]
        WorkingHours.objects.update_or_create(
            staff=staff,
            day_of_week=day,
            defaults={
                "start_time": serializer.validated_data["start_time"],
                "end_time": serializer.validated_data["end_time"],
            },
        )
        return Response(serializer.data)

    @extend_schema(
        tags=["Staff"],
        summary="حذف يوم عمل",
        operation_id="staff_working_hours_delete",
        responses={204: None},
    )
    def delete(self, request, pk, day_of_week):
        staff = self._get_staff(pk, request.user.business)
        if not staff:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        deleted, _ = WorkingHours.objects.filter(
            staff=staff, day_of_week=day_of_week
        ).delete()
        if not deleted:
            return Response(
                {"detail": "Working hours not found for this day."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
