from django.db import models


class Standing(models.Model):
    season = models.ForeignKey(
        "fixture.LeagueSeason",
        on_delete=models.CASCADE,
        related_name="standings"
    )

    team = models.ForeignKey(
        "fixture.Team",
        on_delete=models.CASCADE,
        related_name="standings"
    )

    rank = models.PositiveIntegerField()
    points = models.IntegerField(default=0)
    goals_diff = models.IntegerField(default=0)

    group = models.CharField(max_length=150, blank=True)
    form = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)

    all_stats = models.JSONField(default=dict, blank=True)
    home_stats = models.JSONField(default=dict, blank=True)
    away_stats = models.JSONField(default=dict, blank=True)

    api_updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["rank"]
        constraints = [
            models.UniqueConstraint(
                fields=["season", "team", "group"],
                name="unique_team_season_standing"
            )
        ]

    def __str__(self):
        return f"{self.rank}. {self.team.name}"