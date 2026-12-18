from django.urls import path

from news_app.views.blog_views import BlogDetailView, BlogListCreateView, BlogTrackViewView

urlpatterns = [
    path("", BlogListCreateView.as_view(), name="blog-list"),
    path("<slug:slug>/", BlogDetailView.as_view(), name="blog-detail"),
    path("<slug:slug>/view/", BlogTrackViewView.as_view(), name="blog-view"),
]
