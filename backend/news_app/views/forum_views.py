from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly

from news_app.models import ForumComment, ForumPost
from news_app.permissions import IsOwnerOrChief
from news_app.serializers import ForumCommentSerializer, ForumPostSerializer
from news_app.utils.pagination import StandardPagination


class ForumListCreateView(generics.ListCreateAPIView):
    serializer_class = ForumPostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = StandardPagination
    queryset = ForumPost.objects.select_related("author")

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class ForumDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ForumPostSerializer
    queryset = ForumPost.objects.select_related("author")

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [IsAuthenticatedOrReadOnly()]
        return [IsAuthenticated(), IsOwnerOrChief()]


class ForumRepliesView(generics.ListCreateAPIView):
    serializer_class = ForumCommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = StandardPagination

    def _post(self):
        return get_object_or_404(ForumPost, pk=self.kwargs["post_id"])

    def get_queryset(self):
        return ForumComment.objects.filter(forum_post=self._post()).select_related("author")

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, forum_post=self._post())


class ForumReplyDeleteView(generics.DestroyAPIView):
    queryset = ForumComment.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrChief]
