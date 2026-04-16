from django.db import transaction
from rest_framework import serializers

from businesses.models import Business
from .models import User


class RegisterBusinessSerializer(serializers.Serializer):
    """
    تسجيل منشأة جديدة: ينشئ Business + User(admin) في خطوة واحدة.
    """
    # Business fields
    business_name = serializers.CharField(max_length=255)
    business_email = serializers.EmailField()
    business_phone = serializers.CharField(max_length=50, required=False, allow_blank=True)

    # Admin user fields
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)

    def validate_business_email(self, value):
        if Business.objects.filter(email=value).exists():
            raise serializers.ValidationError("A business with this email already exists.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        business = Business.objects.create(
            name=validated_data["business_name"],
            email=validated_data["business_email"],
            phone=validated_data.get("business_phone", ""),
        )
        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            role=User.Role.ADMIN,
            business=business,
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "role", "business", "is_active", "created_at")
        read_only_fields = ("id", "role", "business", "is_active", "created_at")
