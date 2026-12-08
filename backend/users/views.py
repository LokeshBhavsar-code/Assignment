
from rest_framework import generics, permissions, status, views  # type: ignore
from rest_framework.permissions import IsAuthenticated  # type: ignore
from rest_framework.response import Response  # type: ignore

from .serializer import (
    UserLoginSerializer,
    UserProfileSerializer,
    UserRegistrationSerializer,
)
from .services import (
    UserLoginService,
    UserProfileService,
    UserRegistrationService,
)


class UserRegistrationView(generics.CreateAPIView):

    permission_classes = (permissions.AllowAny,)
    serializer_class = UserRegistrationSerializer

    def post(self, request):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = UserRegistrationService.register(
            serializer.validated_data
        )

        tokens = UserLoginService.generate_tokens(user)

        return Response(
            {
                "user": UserProfileSerializer(user).data,
                **tokens
            },
            status=status.HTTP_201_CREATED
        )


class UserLoginView(views.APIView):

    permission_classes = (permissions.AllowAny,)

    def post(self, request):

        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = UserLoginService.authenticate_user(
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"]
        )

        if user is None:
            return Response(
                {"detail": "Invalid credentials"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        tokens = UserLoginService.generate_tokens(user)

        return Response(
            {
                "user": UserProfileSerializer(user).data,
                **tokens
            },
            status=status.HTTP_200_OK
        )


class UserProfileView(generics.RetrieveAPIView):

    permission_classes = (IsAuthenticated,)
    serializer_class = UserProfileSerializer

    def get(self, request):

        user = UserProfileService.get_profile(request.user)

        serializer = self.get_serializer(user)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
