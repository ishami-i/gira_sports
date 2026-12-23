from django.urls import path

from .views import FixtureLineupsView, FixtureListView

urlpatterns = [
    path("", FixtureListView.as_view()),
    path("<int:external_id>/lineups/", FixtureLineupsView.as_view()),
]