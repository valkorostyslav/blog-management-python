from django.contrib.auth import authenticate
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from users.serializers import JWTAuthResponse, LoginSerializer, RegisterSerializer


class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=LoginSerializer,
        responses={
            200: JWTAuthResponse,
            401: {"type": "object", "properties": {"message": {"type": "string"}}},
        },
        summary="Login",
        description="Login user and get JWT token",
        tags=["auth-controller"],
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username_or_email = serializer.validated_data["username_or_email"]
        password = serializer.validated_data["password"]

        user = None
        if "@" in username_or_email:
            from django.contrib.auth import get_user_model

            User = get_user_model()
            try:
                user_obj = User.objects.get(email=username_or_email)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass
        else:
            user = authenticate(username=username_or_email, password=password)

        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response(
                {"access_token": str(refresh.access_token), "token_type": "Bearer"},
                status=status.HTTP_200_OK,
            )

        return Response({"message": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=RegisterSerializer,
        responses={
            201: {
                "type": "object",
                "properties": {
                    "message": {"type": "string"},
                },
                "example": {"message": "User registered successfully!"},
            }
        },
        summary="Register",
        description="Register new user",
        tags=["auth-controller"],
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "User registered successfully!"}, status=status.HTTP_201_CREATED
        )
