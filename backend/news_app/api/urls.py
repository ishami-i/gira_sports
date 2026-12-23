from django.urls import include, path

urlpatterns = [
    path("v1/auth/", include("news_app.api.v1.auth_urls")),
    path("v1/users/", include("news_app.api.v1.user_urls")),
    path("v1/categories/", include("news_app.api.v1.category_urls")),
    path("v1/articles/", include("news_app.api.v1.article_urls")),
    path("v1/comments/", include("news_app.api.v1.comment_urls")),
    path("v1/blog/", include("news_app.api.v1.blog_urls")),
    path("v1/forum/", include("news_app.api.v1.forum_urls")),
    path("v1/search/", include("news_app.api.v1.search_urls")),
    path("v1/fixtures/", include("fixture.urls")),
    path("v1/videos/", include("news_app.api.v1.video_urls")),
]