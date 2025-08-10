# The complete backend/users/serializers.py file

from rest_framework import serializers
from tenants.models import Tenant
from .models import CustomUser
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from tenants.serializers import TenantSerializer # <-- MAKE SURE TO ADD THIS NEW IMPORT

# --- THIS CLASS STAYS THE SAME ---
class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # You can add custom claims to the token here if you want.
        return token

# --- THIS CLASS STAYS THE SAME ---
class RegisterSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(max_length=255, write_only=True)

    class Meta:
        model = CustomUser
        fields = ('email', 'password', 'company_name')
        extra_kwargs = {'password': {'write_only': True}}

    def validate_company_name(self, value):
        if Tenant.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError("A tenant with this company name already exists.")
        return value

    def validate_email(self, value):
        if CustomUser.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with this email address already exists.")
        return value

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        if not any(char.isupper() for char in value):
            raise serializers.ValidationError("Password must contain at least one uppercase letter.")
        return value

    def create(self, validated_data):
        tenant = Tenant.objects.create(name=validated_data['company_name'])
        user = CustomUser.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            tenant=tenant
        )
        return user

# --- ADD THIS NEW CLASS AT THE BOTTOM OF THE FILE ---
class UserProfileSerializer(serializers.ModelSerializer):
    tenant = TenantSerializer(read_only=True)

    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name', 'tenant')