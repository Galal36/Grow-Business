
from django.urls import path
# Update this import to include UserProfileView
from .views import RegisterView, MyTokenObtainPairView, UserProfileView 
from rest_framework_simplejwt.views import TokenRefreshView 

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', MyTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('me/', UserProfileView.as_view(), name='user_profile'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'), 

]