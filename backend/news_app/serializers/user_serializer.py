import re

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from news_app.models import User

PHONE_RE = re.compile(r"^\+?\d{9,15}$")


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "name", "email", "phone_number", "role", "created_at"]
        read_only_fields = fields


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["name", "email", "phone_number", "password"]

    def validate_name(self, value):
        value = value.strip()
        if not re.match(r"^[^\W\d_]+(?:[ '\-.][^\W\d_]+)*\.?$", value, re.UNICODE):
            raise serializers.ValidationError("Use letters and spaces only.")
        return value

    def validate_phone_number(self, value):
        value = re.sub(r"[\s\-()]", "", value)
        if not PHONE_RE.match(value):
            raise serializers.ValidationError("Enter a valid phone number (9-15 digits, optional +).")
        return value

    def validate_email(self, value):
        return value.lower()

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        # Public sign-up always creates a Viewer; roles are granted by the chief editor.
        return User.objects.create_user(role=User.Role.VIEWER, **validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(
            request=self.context.get("request"),
            username=attrs["email"].lower(),
            password=attrs["password"],
        )
        if not user:
            raise serializers.ValidationError("Incorrect email or password.")
        attrs["user"] = user
        return attrs


class RoleSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=User.Role.choices)
