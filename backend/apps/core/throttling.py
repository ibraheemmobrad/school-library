from rest_framework.request import Request
from rest_framework.throttling import SimpleRateThrottle
from rest_framework.views import APIView


class IpRateThrottle(SimpleRateThrottle):
    """Throttle by client IP for every request, authenticated or not (login endpoints)."""

    def get_cache_key(self, request: Request, view: APIView) -> str:
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class LoginBurstThrottle(IpRateThrottle):
    scope = "login_burst"


class LoginSustainedThrottle(IpRateThrottle):
    scope = "login_sustained"


class CodeLoginBurstThrottle(IpRateThrottle):
    scope = "code_login_burst"


class CodeLoginSustainedThrottle(IpRateThrottle):
    scope = "code_login_sustained"
