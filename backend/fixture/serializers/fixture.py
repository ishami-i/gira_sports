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