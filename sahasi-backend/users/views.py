# users/views.py
from rest_framework import generics, viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from .serializers import RegisterSerializer, UserSerializer, ChangePasswordSerializer, TrustedContactSerializer
from .models import TrustedContact
from rest_framework_simplejwt.tokens import RefreshToken
from django.shortcuts import get_object_or_404
from .models import Location, SafePlace, ChatMessage    # updated import
from .serializers import LocationSerializer, SafePlaceSerializer, ChatMessageSerializer



User = get_user_model()


class RegisterView(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer
    queryset = User.objects.all()

class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_object(self):
        return self.request.user

class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response({"old_password": ["Wrong password."]}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(serializer.validated_data["new_password"])
        user.save()
        return Response({"detail": "Password updated successfully."}, status=status.HTTP_200_OK)

class TrustedContactViewSet(viewsets.ModelViewSet):
    serializer_class = TrustedContactSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        return TrustedContact.objects.filter(owner=self.request.user).order_by("-created_at")
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response({"detail": "Refresh token required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"detail": "Logged out."}, status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response({"detail": "Invalid token."}, status=status.HTTP_400_BAD_REQUEST)

#1. Update current user's location
class UpdateLocationView(generics.CreateAPIView):
    serializer_class = LocationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# 2. Get latest location of a user (only if trusted contact in future)
class CurrentLocationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, user_id=None):
        if user_id:
            # fetch location of a specific user
            user = get_object_or_404(User, id=user_id)
        else:
            # default to current logged-in user
            user = request.user

        location = Location.objects.filter(user=user).order_by("-timestamp").first()
        if not location:
            return Response({"detail": "No location found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = LocationSerializer(location)
        return Response(serializer.data, status=status.HTTP_200_OK)

class SafePlaceViewSet(viewsets.ModelViewSet):
    queryset = SafePlace.objects.all().order_by("-created_at")
    serializer_class = SafePlaceSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Optional: filter safe places by category
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        category = request.query_params.get("category")
        if category:
            queryset = queryset.filter(category=category)
        return Response(SafePlaceSerializer(queryset, many=True).data)
    

class ChatMessageViewSet(viewsets.ModelViewSet):
    serializer_class = ChatMessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return ChatMessage.objects.filter(sender=user) | ChatMessage.objects.filter(receiver=user)

    def perform_create(self, serializer):
        receiver_id = self.request.data.get("receiver_id")
        if not receiver_id:
            raise serializers.ValidationError({"receiver_id": "Receiver ID required"})
        receiver = get_object_or_404(User, id=receiver_id)
        serializer.save(sender=self.request.user, receiver=receiver)