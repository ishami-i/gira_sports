from rest_framework import serializers

from news_app.models import Category
from news_app.utils.slug_generator import unique_slug


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description"]
        read_only_fields = ["slug"]

    def create(self, validated_data):
        validated_data["slug"] = unique_slug(Category, validated_data["name"], max_length=60)
        return super().create(validated_data)
