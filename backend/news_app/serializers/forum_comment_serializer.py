from rest_framework import serializers

from news_app.models import ForumComment


class ForumCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)

    class Meta:
        model = ForumComment
        fields = ["id", "content", "created_at", "author_id", "author_name"]
        read_only_fields = ["id", "created_at", "author_id", "author_name"]

    def validate_content(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Reply cannot be empty.")
        return value
