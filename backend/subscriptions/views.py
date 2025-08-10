# The updated backend/subscriptions/views.py file

from django.conf import settings 
import stripe 

from rest_framework import viewsets, generics, status
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from .models import Plan, Subscription
from .serializers import PlanSerializer, SubscriptionSerializer
from django.views.decorators.csrf import csrf_exempt

# --- PlanViewSet stays the same ---
class PlanViewSet(viewsets.ModelViewSet):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer
    permission_classes = [IsAdminUser]

# --- PlanListView stays the same ---
class PlanListView(generics.ListAPIView):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer
    permission_classes = [IsAuthenticated]


# --- SubscriptionView is now completely changed ---
class SubscriptionView(generics.GenericAPIView):
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        """
        Creates a Stripe Checkout Session for the selected plan.
        """
        plan_id = request.data.get('plan_id')
        
        if not plan_id:
            return Response({"detail": "plan_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            plan = Plan.objects.get(id=plan_id)
        except Plan.DoesNotExist:
            return Response({"detail": "Plan not found."}, status=status.HTTP_404_NOT_FOUND)

        stripe.api_key = settings.STRIPE_SECRET_KEY
        
        price_in_cents = int(plan.price * 100)

        try:
            checkout_session = stripe.checkout.Session.create(
                client_reference_id=request.user.id,
                line_items=[
                    {
                        'price_data': {
                            'currency': 'usd',
                            'product_data': {
                                'name': plan.name,
                            },
                            'unit_amount': price_in_cents,
                            # --- THIS IS THE NEW PART ---
                            'recurring': {'interval': 'month'}, 
                        },
                        'quantity': 1,
                    },
                ],
                mode='subscription',
                success_url='http://localhost:3000/payment-success?session_id={CHECKOUT_SESSION_ID}',
                cancel_url='http://localhost:3000/payment-cancelled',
            )
            return Response({'sessionId': checkout_session.id})

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class StripeWebhookView(generics.GenericAPIView):
    def post(self, request, *args, **kwargs):
        stripe.api_key = settings.STRIPE_SECRET_KEY
        webhook_secret = settings.STRIPE_WEBHOOK_SECRET
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        event = None

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, webhook_secret
            )
        except ValueError as e:
            # Invalid payload
            return Response(status=status.HTTP_400_BAD_REQUEST)
        except stripe.error.SignatureVerificationError as e:
            # Invalid signature
            return Response(status=status.HTTP_400_BAD_REQUEST)

        # Handle the checkout.session.completed event
        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            user_id = session.get('client_reference_id')
            
            try:
                user = CustomUser.objects.get(id=user_id)
                tenant = user.tenant
                
                # Here you need to get the plan from the session
                # This is a simplified example. A robust solution would store
                # the plan_id in the session's metadata.
                # For now, let's assume the subscription is created/updated here.
                # In a real app, you would retrieve the plan from line_items or metadata.
                
                print(f"Webhook received for user {user.email} in tenant {tenant.name}!")
                # Here you would add the logic to activate the subscription in your DB
                # For example:
                # plan = ...
                # Subscription.objects.update_or_create(tenant=tenant, defaults={'plan': plan, 'is_active': True})

            except CustomUser.DoesNotExist:
                return Response(status=status.HTTP_404_NOT_FOUND)
                
        return Response(status=status.HTTP_200_OK)