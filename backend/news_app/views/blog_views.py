from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from news_app.models import BlogPost
from news_app.models.article import PostStatus
from news_app.permissions import IsOwnerOrChief
from news_app.serializers import BlogPostSerializer
from news_app.utils.pagination import StandardPagination
from news_app.utils.slug_generator import unique_slug


class BlogListCreateView(generics.ListCreateAPIView):
    serializer_class = BlogPostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = StandardPagination

    def get_queryset(self):
        return BlogPost.objects.filter(status=PostStatus.PUBLISHED).select_related("author")

    def perform_create(self, serializer):
        serializer.save(
            author=self.request.user,
            slug=unique_slug(BlogPost, serializer.validated_data["title"]),
            status=PostStatus.PUBLISHED,
        )


class BlogDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BlogPostSerializer
    lookup_field = "slug"
    queryset = BlogPost.objects.filter(status=PostStatus.PUBLISHED).select_related("author")

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [IsAuthenticatedOrReadOnly()]
        return [IsAuthenticated(), IsOwnerOrChief()]


class BlogTrackViewView(APIView):
    permission_classes = []

    def post(self, request, slug):
        from django.db.models import F
        post = get_object_or_404(BlogPost, slug=slug, status=PostStatus.PUBLISHED)
        BlogPost.objects.filter(pk=post.pk).update(views=F("views") + 1)
        return Response({"detail": "view recorded"})
