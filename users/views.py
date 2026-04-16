from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RegisterBusinessSerializer, UserSerializer


class RegisterView(APIView):
    """POST /api/auth/register/ — تسجيل منشأة جديدة مع مستخدم admin."""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Auth"],
        request=RegisterBusinessSerializer,
        responses={201: UserSerializer},
        summary="تسجيل منشأة جديدة",
    )
    def post(self, request):
        serializer = RegisterBusinessSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
