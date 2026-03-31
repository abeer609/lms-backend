from django.shortcuts import render
from .serializers import GoogleOAuthTokenSerializer
from rest_framework.generics import CreateAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from djoser.utils import login_user
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from .serializers import (
GoogleOAuthTokenSerializer
)


class GoogleOAuthTokenView(APIView):
    queryset = None
    serializer_class = GoogleOAuthTokenSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({"refresh": str(refresh), "access": str(refresh.access_token)})

