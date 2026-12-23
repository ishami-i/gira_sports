from rest_framework import serializers
from fixture.models import LineupPlayer


class LineupPlayerSerializer(serializers.ModelSerializer):

    class Meta:
        model = LineupPlayer
        fields = "__all__"