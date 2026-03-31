from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from course.models import Enrollment
from users.models import User
from djoser.serializers import UserCreateMixin
from django.conf import settings
import requests
from rest_framework.exceptions import ValidationError
from rest_framework import serializers, viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Avg


class CreateUserSerializer(UserCreateMixin, serializers.ModelSerializer):
    password = serializers.CharField(style={"input_type": "password"}, write_only=True)

    class Meta:
        model = User
        fields = ["email", "password", "first_name", "last_name", "role"]


class UserSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(read_only=True)
    is_active = serializers.EmailField(read_only=True)
    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "email", "image", "is_active", "enrollments"]


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token["email"] = user.email
        token["firstName"] = user.first_name
        token["lastName"] = user.last_name
        token["email"] = user.email
        token["image"] = user.image
        token["isActive"] = user.is_active
        token["enrollments"] = user.get_enrollments()

        return token


#


def get_access_token(validated_data):
    GOOGLE_ACCESS_TOKEN_OBTAIN_URL = "https://oauth2.googleapis.com/token"
    data = {
        "code": validated_data.get("code"),
        "client_id": settings.SOCIAL_AUTH_GOOGLE_OAUTH2_KEY,
        "client_secret": settings.SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET,
        "redirect_uri": validated_data.get("redirect_uri"),
        "grant_type": "authorization_code",
    }
    response = requests.post(GOOGLE_ACCESS_TOKEN_OBTAIN_URL, data=data)
    if not response.ok:
        raise ValidationError({"detail": "Could not get access toke from google"})
    return response.json()["access_token"]


# Get user info from google
def google_get_user_info(access_token):
    GOOGLE_USER_INFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"
    response = requests.get(GOOGLE_USER_INFO_URL, params={"access_token": access_token})

    if not response.ok:
        raise ValidationError("Could not get user info from Google.")

    return response.json()


class GoogleOAuthTokenSerializer(serializers.Serializer):
    code = serializers.CharField()
    redirect_uri = serializers.CharField()

    def create(self, validated_data):
        access_token = get_access_token(validated_data)
        user_data = google_get_user_info(access_token)
        try:
            user, is_created = User.objects.get_or_create(
                email=user_data.get("email"),
                first_name=user_data.get("given_name"),
                last_name=user_data.get("family_name"),
                image=user_data.get("picture"),
                is_active=True,
            )
        except:
            raise ValidationError({"detail": "user with this email already exists"})
        return user


