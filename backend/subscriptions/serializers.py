# backend/subscriptions/serializers.py
from rest_framework import serializers
from .models import Plan, Subscription
from tenants.serializers import TenantSerializer # <-- Add this import


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ('id', 'name', 'price', 'max_users')
class SubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)
    tenant = TenantSerializer(read_only=True)
    plan_id = serializers.UUIDField(write_only=True) # Used to select a plan when subscribing

    class Meta:
        model = Subscription
        fields = ('id', 'plan', 'tenant', 'is_active', 'start_date', 'plan_id')
