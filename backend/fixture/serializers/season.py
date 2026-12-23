from rest_framework import serializers
from fixture.models import LeagueSeason
from .league import LeagueSerializer


class LeagueSeasonSerializer(serializers.ModelSerializer):

    league = LeagueSerializer(read_only=True)

    class Meta:
        model = LeagueSeason
        fields = "__all__"