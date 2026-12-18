from django.urls import path

from news_app.views.video_views import VideoListView

urlpatterns = [path("", VideoListView.as_view(), name="video-list")]
