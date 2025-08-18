# users/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (RegisterView, MeView, ChangePasswordView, TrustedContactViewSet, LogoutView, UpdateLocationView, CurrentLocationView,SafePlaceViewSet,ChatMessageViewSet
)

router = DefaultRouter()
router.register(r"trusted-contacts", TrustedContactViewSet, basename="trustedcontacts")
router.register(r"safe-places", SafePlaceViewSet, basename="safeplaces")
router.register(r"chat", ChatMessageViewSet, basename="chat")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("me/", MeView.as_view(), name="me"),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("", include(router.urls)),
    path("location/update/", UpdateLocationView.as_view(), name="update_location"),
    path("location/current/", CurrentLocationView.as_view(), name="current_location"),
    path("location/current/<int:user_id>/", CurrentLocationView.as_view(), name="current_location_user"),
]

