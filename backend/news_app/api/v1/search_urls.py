from django.urls import path

from news_app.views.search_views import SearchView

urlpatterns = [path("", SearchView.as_view(), name="search")]
