from django.urls import path

from news_app.views.article_views import (
    ArticleCommentsView, ArticleDetailView, ArticleListCreateView, MyArticlesView,
    ReviewQueueView, TrackViewView, TrendingArticlesView,
)

urlpatterns = [
    path("", ArticleListCreateView.as_view(), name="article-list"),
    path("trending/", TrendingArticlesView.as_view(), name="article-trending"),
    path("mine/", MyArticlesView.as_view(), name="article-mine"),
    path("review/", ReviewQueueView.as_view(), name="article-review"),
    path("<slug:slug>/", ArticleDetailView.as_view(), name="article-detail"),
    path("<slug:slug>/view/", TrackViewView.as_view(), name="article-view"),
    path("<slug:slug>/comments/", ArticleCommentsView.as_view(), name="article-comments"),
]
