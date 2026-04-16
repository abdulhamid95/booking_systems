from rest_framework import status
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

    def get(self, request):
        staff = Staff.objects.filter(
            business=request.user.business
        ).select_related("user").prefetch_related("working_hours", "staff_services__service")
        return Response(StaffSerializer(staff, many=True).data)

    def post(self, request):
        serializer = CreateStaffSerializer(
            data=request.data,
            context={"business": request.user.business},
        )
        if serializer.is_valid():
            staff = serializer.save()
            return Response(StaffSerializer(staff).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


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
    PUT /api/staff/{id}/working-hours/ — تحديث أوقات عمل الموظف (استبدال كامل لليوم المحدد)
    """
    permission_classes = [IsBusinessAdmin]

    def _get_staff(self, pk, business):
        try:
            return Staff.objects.get(pk=pk, business=business)
        except Staff.DoesNotExist:
            return None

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
