from rest_framework import serializers
from fixture.models import Fixture
from .team import TeamSerializer
from .season import LeagueSeasonSerializer
from .lineup import LineupSerializer


class FixtureSerializer(serializers.ModelSerializer):

    season = LeagueSeasonSerializer(read_only=True)

    home_team = TeamSerializer(read_only=True)
    away_team = TeamSerializer(read_only=True)

    lineups = LineupSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Fixture
        fields = "__all__"

class FixtureListSerializer(serializers.ModelSerializer):
    """Just what the scores page shows."""
    home_team = TeamSerializer(read_only=True)
    away_team = TeamSerializer(read_only=True)
    league = serializers.CharField(source="season.league.name", read_only=True)

    class Meta:
        model = Fixture
        fields = [
            "external_id", "league", "round", "date", "venue_name", "status_short",
            "status_long", "elapsed", "home_team", "away_team", "home_goals", "away_goals",
        ]