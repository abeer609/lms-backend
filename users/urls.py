from django.urls import path, include
from .views import GoogleOAuthTokenView
from django.urls import path, include
from rest_framework.routers import DefaultRouter






urlpatterns = [
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.jwt")),
    path("auth/", include("djoser.social.urls")),
    path("auth/oauth/token/", GoogleOAuthTokenView.as_view()),
    # path("auth/social/", include("djoser.social.urls")),
]
