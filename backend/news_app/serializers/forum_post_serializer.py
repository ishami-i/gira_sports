from rest_framework import serializers

from news_app.models import ForumPost


class ForumPostSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)
    reply_count = serializers.IntegerField(source="comments.count", read_only=True)

    class Meta:
        model = ForumPost
        fields = ["id", "title", "content", "created_at", "author_id", "author_name", "reply_count"]
        read_only_fields = ["id", "created_at", "author_id", "author_name", "reply_count"]
