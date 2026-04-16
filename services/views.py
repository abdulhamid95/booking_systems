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

    def get(self, request):
        services = Service.objects.filter(business=request.user.business)
        return Response(ServiceSerializer(services, many=True).data)

    def post(self, request):
        serializer = ServiceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(business=request.user.business)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ServiceDetailView(APIView):
    """
    PATCH /api/services/{id}/ — تعديل خدمة أو تفعيلها/إيقافها
    """
    permission_classes = [IsBusinessAdmin]

    def _get_service(self, pk, business):
        try:
            return Service.objects.get(pk=pk, business=business)
        except Service.DoesNotExist:
            return None

    def patch(self, request, pk):
        service = self._get_service(pk, request.user.business)
        if not service:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = ServiceSerializer(service, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
