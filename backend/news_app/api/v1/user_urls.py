from django.urls import path

from news_app.views.user_views import UserListView, UserRoleView

urlpatterns = [
    path("", UserListView.as_view(), name="user-list"),
    path("<int:user_id>/role/", UserRoleView.as_view(), name="user-role"),
]
