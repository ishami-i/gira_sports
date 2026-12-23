from rest_framework import serializers
from fixture.models import Lineup
from .team import TeamSerializer
from .lineup_player import LineupPlayerSerializer


class LineupSerializer(serializers.ModelSerializer):

    team = TeamSerializer(read_only=True)

    players = LineupPlayerSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Lineup
        fields = "__all__"