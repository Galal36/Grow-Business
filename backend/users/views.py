from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import RegisterSerializer, MyTokenObtainPairSerializer, UserProfileSerializer

# The custom Login View
class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer

    # We added this method for debugging. It can be left in or removed.
    def post(self, request, *args, **kwargs):
        print("--- My CUSTOM Login View was called! ---")
        return super().post(request, *args, **kwargs)


# The user Registration View
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "user": user.email,
                "tenant": user.tenant.name,
                "message": "User created successfully."
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# The protected User Profile View
class UserProfileView(APIView):
    permission_classes = [IsAuthenticated] # This is what protects the view

    def get(self, request):
        # request.user is automatically populated by the JWT authentication
        # with the user instance corresponding to the token.
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)