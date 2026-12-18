from django.db.models import Q

from news_app.models import BlogPost, ForumPost
from news_app.models.article import PostStatus
from news_app.services.article_service import filter_articles, published_articles

MIN_QUERY_LENGTH = 2
LIMIT = 20


def clean_query(query):
    return (query or "").strip()


def search_articles(query):
    query = clean_query(query)
    if len(query) < MIN_QUERY_LENGTH:
        return []
    return list(filter_articles(published_articles(), query=query)[:LIMIT])


def search_blog_posts(query):
    query = clean_query(query)
    if len(query) < MIN_QUERY_LENGTH:
        return []
    return list(
        BlogPost.objects.filter(status=PostStatus.PUBLISHED)
        .filter(Q(title__icontains=query) | Q(content__icontains=query))
        .select_related("author")[:LIMIT]
    )


def search_forum_posts(query):
    query = clean_query(query)
    if len(query) < MIN_QUERY_LENGTH:
        return []
    return list(
        ForumPost.objects.filter(Q(title__icontains=query) | Q(content__icontains=query))
        .select_related("author")[:LIMIT]
    )
