# The updated backend/subscriptions/urls.py file

from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import PlanViewSet, PlanListView, SubscriptionView, StripeWebhookView 

# The router for the admin-only Plan CRUD endpoints
router = DefaultRouter()
router.register(r'admin/plans', PlanViewSet, basename='plan')

# URLs for regular authenticated tenants
urlpatterns = [
    path('plans/', PlanListView.as_view(), name='plan-list'),
    path('subscribe/', SubscriptionView.as_view(), name='subscription-manage'),
    path('webhooks/stripe/', StripeWebhookView.as_view(), name='stripe-webhook'), 

]

# Add the router's URLs to the list
urlpatterns += router.urls