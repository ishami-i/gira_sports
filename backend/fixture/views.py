import logging
from datetime import timedelta

from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from news_app.utils.pagination import StandardPagination

from .models import Fixture, SyncState
from .serializers import FixtureListSerializer, LineupSerializer
from .services.api_client import APIFootballError
from .services.lineups import FINISHED, ensure_lineups

logger = logging.getLogger(__name__)


class FixtureListView(ListAPIView):
    """GET /fixtures/?view=all|upcoming|results (from the database only)."""
    serializer_class = FixtureListSerializer
    pagination_class = StandardPagination
    permission_classes = [AllowAny]
    authentication_classes = []

    def get_queryset(self):
        matches = Fixture.objects.select_related("season__league", "home_team", "away_team")
        view = self.request.query_params.get("view")
        if view == "all":
            return matches.order_by("date", "pk")
        if view == "results":
            return matches.filter(status_short__in=FINISHED).order_by("-date", "pk")
        # Includes matches in play, whose kickoff is already in the past.
        since = timezone.now() - timedelta(hours=12)
        return matches.filter(date__gte=since).exclude(status_short__in=FINISHED).order_by("date", "pk")

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        state = SyncState.objects.filter(name="fixtures").first()
        response.data["last_synced"] = state.last_success if state else None
        return response


class FixtureLineupsView(APIView):
    """GET /fixtures/<id>/lineups/ - database first, API only when missing."""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, external_id):
        fixture = get_object_or_404(Fixture, external_id=external_id)
        try:
            ensure_lineups(fixture)
        except APIFootballError as error:
            logger.warning("Lineups for %s failed: %s", external_id, error)
            if not fixture.lineups.exists():
                return Response({"detail": "Lineups can't be loaded right now. Try again in a minute."}, status=503)

        lineups = fixture.lineups.select_related("team").prefetch_related("players")
        # Home side first
        ordered = sorted(lineups, key=lambda l: l.team_id != fixture.home_team_id)
        return Response({"results": LineupSerializer(ordered, many=True).data})