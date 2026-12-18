from rest_framework import serializers

from news_app.models import Article, Category
from news_app.models.article import PostStatus


class ArticleListSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    category_slug = serializers.CharField(source="category.slug", read_only=True)

    class Meta:
        model = Article
        fields = ["id", "title", "slug", "summary", "status", "views", "published_at",
                  "created_at", "author_name", "category_name", "category_slug"]


class ArticleDetailSerializer(ArticleListSerializer):
    author_id = serializers.IntegerField(read_only=True)
    comment_count = serializers.IntegerField(source="comments.count", read_only=True)

    class Meta(ArticleListSerializer.Meta):
        fields = ArticleListSerializer.Meta.fields + ["content", "author_id", "comment_count"]


class ArticleWriteSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(slug_field="slug", queryset=Category.objects.all())

    class Meta:
        model = Article
        fields = ["title", "summary", "content", "category", "status"]
        extra_kwargs = {"status": {"required": False}}

    def validate_title(self, value):
        value = value.strip()
        if len(value) < 5:
            raise serializers.ValidationError("Headline must be at least 5 characters.")
        return value

    def validate_content(self, value):
        if len(value.strip()) < 20:
            raise serializers.ValidationError("Article body is too short.")
        return value

    def validate_status(self, value):
        user = self.context["request"].user
        # Authors can save a draft or submit for editing; only editors/chief editors publish.
        if value in (PostStatus.PUBLISHED, PostStatus.ARCHIVED) and not (user.is_editor or user.is_chief_editor):
            raise serializers.ValidationError("Only editors can publish or archive articles.")
        return value
