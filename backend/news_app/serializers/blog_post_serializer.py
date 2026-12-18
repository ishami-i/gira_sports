from rest_framework import serializers

from news_app.models import BlogPost


class BlogPostSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)

    class Meta:
        model = BlogPost
        fields = ["id", "title", "slug", "content", "status", "views", "created_at", "author_id", "author_name"]
        read_only_fields = ["id", "slug", "views", "created_at", "author_id", "author_name"]
