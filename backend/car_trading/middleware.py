from django.contrib.auth.models import AnonymousUser
from django.utils import timezone

from car_trading.models import ApiSessionToken


class ApiBearerAuthMiddleware:
    """
    For /api/* requests, authenticate by Authorization: Bearer <token>.
    This avoids Django session-cookie cross-tab sharing.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/api/"):
            auth = request.META.get("HTTP_AUTHORIZATION", "") or ""
            token_value = ""
            if auth.lower().startswith("bearer "):
                token_value = auth[7:].strip()

            if token_value:
                now = timezone.now()
                tok = (
                    ApiSessionToken.objects.select_related("user")
                    .filter(token=token_value, revoked_at__isnull=True, expires_at__gt=now)
                    .first()
                )
                if tok:
                    request.user = tok.user
                    request.api_token = tok
                else:
                    request.user = AnonymousUser()
                    request.api_token = None
            else:
                request.user = AnonymousUser()
                request.api_token = None

        return self.get_response(request)

