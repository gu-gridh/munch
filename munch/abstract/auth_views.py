"""
Login status endpoint for the frontend.

Users log in through the Django admin (/admin/login/), which sets a `sessionid`
cookie. The frontend asks this endpoint whether that session is valid and shows
or hides annotations accordingly.

    GET /api/auth/me/  -> {"signedIn": true} or {"signedIn": false}

No user details are exposed.
"""

from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class MeView(APIView):
    """Report whether the request carries a valid session (always 200)."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"signedIn": request.user.is_authenticated})
