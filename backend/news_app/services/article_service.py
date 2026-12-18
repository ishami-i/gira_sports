from datetime import timedelta

from django.db.models import F, Q
from django.utils import timezone

from news_app.models import Article
from news_app.models.article import PostStatus
from news_app.utils.slug_generator import unique_slug


def published_articles():
    return Article.objects.filter(status=PostStatus.PUBLISHED).select_related("author", "category")


def trending_articles(limit=5, days=30):
    """Most-read published articles from the last `days` days."""
    since = timezone.now() - timedelta(days=days)
    return published_articles().filter(published_at__gte=since).order_by("-views", "-published_at")[:limit]


def filter_articles(qs, category=None, query=None):
    if category:
        qs = qs.filter(category__slug=category)
    if query:
        qs = qs.filter(Q(title__icontains=query) | Q(summary__icontains=query) | Q(content__icontains=query))
    return qs


def save_article(serializer, author):
    """Create/update an article, assigning slug and publish date as needed."""
    instance = serializer.instance
    status = serializer.validated_data.get("status", instance.status if instance else PostStatus.DRAFT)
    extra = {}
    if instance is None:
        extra["author"] = author
        extra["slug"] = unique_slug(Article, serializer.validated_data["title"])
    if status == PostStatus.PUBLISHED and not (instance and instance.published_at):
        extra["published_at"] = timezone.now()
    return serializer.save(**extra)


def increment_views(article_id):
    return Article.objects.filter(id=article_id, status=PostStatus.PUBLISHED).update(views=F("views") + 1)
