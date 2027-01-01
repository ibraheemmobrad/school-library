from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.access_codes.formatting import normalize_access_code
from apps.access_codes.models import CODE_LENGTH, AccessCode
from apps.core.roles import CAPABILITY_VALUES, Role, capabilities_for
from apps.users.models import User


class StaffLoginInputSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(max_length=128, trim_whitespace=False)


class CodeLoginInputSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=40)

    def validate_code(self, value: str) -> str:
        normalized = normalize_access_code(value)
        if len(normalized) != CODE_LENGTH or not normalized.isascii() or not normalized.isdigit():
            raise serializers.ValidationError("The code must be 10 digits.")
        return normalized


class StaffUserOutputSerializer(serializers.ModelSerializer):
    role = serializers.ChoiceField(choices=Role.choices, read_only=True)
    capabilities = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("public_id", "email", "full_name", "role", "capabilities")
        read_only_fields = fields

    @extend_schema_field(
        serializers.ListField(child=serializers.ChoiceField(choices=CAPABILITY_VALUES))
    )
    def get_capabilities(self, user: User) -> list[str]:
        return capabilities_for(user.role)


class CodeHolderOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessCode
        fields = ("label", "expires_at")
        read_only_fields = fields


class SessionOutputSerializer(serializers.Serializer):
    kind = serializers.ChoiceField(choices=["anonymous", "staff", "code_holder"], read_only=True)
    user = StaffUserOutputSerializer(allow_null=True, read_only=True)
    access_code = CodeHolderOutputSerializer(allow_null=True, read_only=True)
