from django.db import models


class Lineup(models.Model):
    fixture = models.ForeignKey(
        "fixture.Fixture",
        on_delete=models.CASCADE,
        related_name="lineups"
    )

    team = models.ForeignKey(
        "fixture.Team",
        on_delete=models.CASCADE,
        related_name="lineups"
    )

    formation = models.CharField(max_length=20, blank=True)

    colors = models.JSONField(default=dict, blank=True)

    coach_external_id = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    coach_name = models.CharField(max_length=150, blank=True)
    coach_photo = models.URLField(max_length=500, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["fixture", "team"],
                name="unique_fixture_team_lineup"
            )
        ]

    def __str__(self):
        return f"{self.team.name} - {self.fixture}"