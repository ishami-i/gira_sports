from rest_framework import serializers
from fixture.models import Standing
from .team import TeamSerializer
from .season import LeagueSeasonSerializer


class StandingSerializer(serializers.ModelSerializer):

    team = TeamSerializer(read_only=True)
    season = LeagueSeasonSerializer(read_only=True)

    class Meta:
        model = Standing
        fields = "__all__"