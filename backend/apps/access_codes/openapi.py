from drf_spectacular.extensions import OpenApiAuthenticationExtension


class AccessCodeSessionScheme(OpenApiAuthenticationExtension):
    target_class = "apps.access_codes.authentication.AccessCodeSessionAuthentication"
    name = "accessCodeSession"

    def get_security_definition(self, auto_schema: object) -> dict[str, str]:
        return {"type": "apiKey", "in": "cookie", "name": "sessionid"}
