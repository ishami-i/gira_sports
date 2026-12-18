from django.urls import path

from news_app.views.forum_views import (
    ForumDetailView, ForumListCreateView, ForumRepliesView, ForumReplyDeleteView,
)

urlpatterns = [
    path("", ForumListCreateView.as_view(), name="forum-list"),
    path("replies/<int:pk>/", ForumReplyDeleteView.as_view(), name="forum-reply-delete"),
    path("<int:pk>/", ForumDetailView.as_view(), name="forum-detail"),
    path("<int:post_id>/replies/", ForumRepliesView.as_view(), name="forum-replies"),
]
