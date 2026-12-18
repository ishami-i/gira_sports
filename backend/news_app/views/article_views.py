from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from news_app.models import Article, Comment
from news_app.models.article import PostStatus
from news_app.permissions import CanModifyArticle, CanWriteNews, IsOwnerOrChief
from news_app.serializers import (
    ArticleDetailSerializer, ArticleListSerializer, ArticleWriteSerializer, CommentSerializer,
)
from news_app.services import article_service
from news_app.utils.pagination import StandardPagination


class ArticleListCreateView(generics.ListCreateAPIView):
    """GET: published articles (?category=<slug>&q=<text>). POST: write an article."""
    pagination_class = StandardPagination

    def get_permissions(self):
        return [CanWriteNews()] if self.request.method == "POST" else [AllowAny()]

    def get_serializer_class(self):
        return ArticleWriteSerializer if self.request.method == "POST" else ArticleListSerializer

    def get_queryset(self):
        qs = article_service.published_articles()
        return article_service.filter_articles(
            qs, self.request.query_params.get("category"), self.request.query_params.get("q")
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        article = article_service.save_article(serializer, request.user)
        return Response(ArticleDetailSerializer(article).data, status=status.HTTP_201_CREATED)


class TrendingArticlesView(generics.ListAPIView):
    serializer_class = ArticleListSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return article_service.trending_articles()


class MyArticlesView(generics.ListAPIView):
    """The signed-in writer's own articles, every status."""
    serializer_class = ArticleListSerializer
    permission_classes = [CanWriteNews]
    pagination_class = StandardPagination

    def get_queryset(self):
        return Article.objects.filter(author=self.request.user).select_related("author", "category")


class ReviewQueueView(generics.ListAPIView):
    """Articles submitted for editing. Editors and chief editors only."""
    serializer_class = ArticleListSerializer
    pagination_class = StandardPagination

    def get_permissions(self):
        return [IsAuthenticated()]

    def get_queryset(self):
        u = self.request.user
        if not (u.is_editor or u.is_chief_editor):
            return Article.objects.none()
        return Article.objects.filter(status=PostStatus.PENDING).select_related("author", "category")


class ArticleDetailView(generics.RetrieveUpdateDestroyAPIView):
    lookup_field = "slug"
    queryset = Article.objects.select_related("author", "category")

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        return [IsAuthenticated(), CanModifyArticle()]

    def get_serializer_class(self):
        return ArticleWriteSerializer if self.request.method in ("PUT", "PATCH") else ArticleDetailSerializer

    def get_object(self):
        article = get_object_or_404(self.get_queryset(), slug=self.kwargs["slug"])
        u = self.request.user
        if article.status != PostStatus.PUBLISHED:
            # Unpublished articles are visible only to people who can work on them.
            allowed = u.is_authenticated and (
                u.is_chief_editor or article.author_id == u.id or (u.is_editor and article.status == PostStatus.PENDING)
            )
            if not allowed:
                from django.http import Http404
                raise Http404
        self.check_object_permissions(self.request, article)
        return article

    def update(self, request, *args, **kwargs):
        article = self.get_object()
        serializer = ArticleWriteSerializer(article, data=request.data, partial=True, context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        article = article_service.save_article(serializer, request.user)
        return Response(ArticleDetailSerializer(article).data)


class TrackViewView(APIView):
    """POST: count one read of a published article."""
    permission_classes = [AllowAny]

    def post(self, request, slug):
        article = get_object_or_404(Article, slug=slug, status=PostStatus.PUBLISHED)
        article_service.increment_views(article.id)
        return Response({"detail": "view recorded"})


class ArticleCommentsView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = StandardPagination

    def _article(self):
        return get_object_or_404(Article, slug=self.kwargs["slug"], status=PostStatus.PUBLISHED)

    def get_queryset(self):
        return Comment.objects.filter(article=self._article()).select_related("author")

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, article=self._article())


class CommentDeleteView(generics.DestroyAPIView):
    queryset = Comment.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrChief]
