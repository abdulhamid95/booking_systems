from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.permissions import IsBusinessAdmin
from .models import Service
from .serializers import ServiceSerializer


class ServiceListCreateView(APIView):
    """
    GET  /api/services/  — قائمة خدمات المنشأة
    POST /api/services/  — إضافة خدمة جديدة
    """
    permission_classes = [IsBusinessAdmin]

    @extend_schema(tags=["Services"], responses=ServiceSerializer(many=True), summary="قائمة الخدمات", operation_id="service_list")
    def get(self, request):
        services = Service.objects.filter(business=request.user.business)
        return Response(ServiceSerializer(services, many=True).data)

    @extend_schema(tags=["Services"], request=ServiceSerializer, responses={201: ServiceSerializer}, summary="إضافة خدمة", operation_id="service_create")
    def post(self, request):
        serializer = ServiceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(business=request.user.business)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ServiceDetailView(APIView):
    """
    GET   /api/services/{id}/ — تفاصيل خدمة واحدة
    PATCH /api/services/{id}/ — تعديل خدمة أو تفعيلها/إيقافها
    """
    permission_classes = [IsBusinessAdmin]

    def _get_service(self, pk, business):
        try:
            return Service.objects.get(pk=pk, business=business)
        except Service.DoesNotExist:
            return None

    @extend_schema(tags=["Services"], responses=ServiceSerializer, summary="تفاصيل خدمة", operation_id="service_retrieve")
    def get(self, request, pk):
        service = self._get_service(pk, request.user.business)
        if not service:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(ServiceSerializer(service).data)

    @extend_schema(tags=["Services"], request=ServiceSerializer, responses=ServiceSerializer, summary="تعديل خدمة", operation_id="service_update")
    def patch(self, request, pk):
        service = self._get_service(pk, request.user.business)
        if not service:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = ServiceSerializer(service, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
