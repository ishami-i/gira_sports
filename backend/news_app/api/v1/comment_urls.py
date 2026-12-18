from django.urls import path

from news_app.views.article_views import CommentDeleteView

urlpatterns = [path("<int:pk>/", CommentDeleteView.as_view(), name="comment-delete")]
