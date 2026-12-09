"""
Session-based authentication endpoints for the frontend.

Uses Django's built-in auth system (django.contrib.auth): the same users and
groups managed in the admin. On login, Django sets a `sessionid` cookie which
DRF's SessionAuthentication then uses on subsequent API requests.

Frontend flow:
    1. GET  /api/auth/csrf/    -> sets the `csrftoken` cookie
    2. POST /api/auth/login/   -> {username, password}, with header X-CSRFToken
    3. GET  /api/auth/me/      -> {"signedIn": true, ...user} or {"signedIn": false}
    4. POST /api/auth/logout/  -> with header X-CSRFToken

All requests must be sent with credentials (fetch: credentials: 'include',
axios: withCredentials: true).
"""

from django.contrib.auth import authenticate, login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(style={"input_type": "password"}, trim_whitespace=False)


def serialize_user(user):
    return {
        "id": user.pk,
        "username": user.get_username(),
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "is_staff": user.is_staff,
        "is_superuser": user.is_superuser,
        "groups": list(user.groups.values_list("name", flat=True)),
        "permissions": sorted(user.get_all_permissions()),
    }


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    """Set the CSRF cookie so the frontend can send it back in X-CSRFToken."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"detail": "CSRF cookie set"})


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    """Log in with username and password and start a session."""

    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = authenticate(
            request,
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
        )
        if user is None:
            return Response(
                {"detail": "Invalid username or password."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        login(request, user)
        return Response(serialize_user(user))


class LogoutView(APIView):
    """End the current session."""

    permission_classes = [AllowAny]

    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """Report whether the request carries a valid session.

    Always 200: {"signedIn": false} for anonymous requests, or
    {"signedIn": true, ...user fields} when logged in (via this API or /admin/login/).
    """

    permission_classes = [AllowAny]

    def get(self, request):
        if not request.user.is_authenticated:
            return Response({"signedIn": False})
        return Response({"signedIn": True, **serialize_user(request.user)})
