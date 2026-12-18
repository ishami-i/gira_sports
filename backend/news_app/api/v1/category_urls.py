from django.urls import path

from news_app.views.category_views import CategoryListCreateView

urlpatterns = [path("", CategoryListCreateView.as_view(), name="category-list")]
