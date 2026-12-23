from django.db import models


class Fixture(models.Model):
    external_id = models.PositiveIntegerField(unique=True)

    season = models.ForeignKey(
        "fixture.LeagueSeason",
        on_delete=models.CASCADE,
        related_name="fixtures"
    )

    home_team = models.ForeignKey(
        "fixture.Team",
        on_delete=models.PROTECT,
        related_name="home_fixtures"
    )

    away_team = models.ForeignKey(
        "fixture.Team",
        on_delete=models.PROTECT,
        related_name="away_fixtures"
    )

    referee = models.CharField(
        max_length=150,
        null=True,
        blank=True
    )

    timezone = models.CharField(max_length=50, blank=True)
    date = models.DateTimeField()

    venue_id = models.PositiveIntegerField(null=True, blank=True)
    venue_name = models.CharField(max_length=200, blank=True)
    venue_city = models.CharField(max_length=150, blank=True)

    round = models.CharField(max_length=150, blank=True)

    status_long = models.CharField(max_length=100, blank=True)
    status_short = models.CharField(max_length=20, blank=True)
    elapsed = models.PositiveIntegerField(null=True, blank=True)
    extra_time = models.PositiveIntegerField(null=True, blank=True)

    home_goals = models.IntegerField(null=True, blank=True)
    away_goals = models.IntegerField(null=True, blank=True)

    score = models.JSONField(default=dict, blank=True)
    periods = models.JSONField(default=dict, blank=True)

    # Last time we asked the API for this match's lineups (limits repeat calls)
    lineups_checked_at = models.DateTimeField(null=True, blank=True)

    home_winner = models.BooleanField(null=True, blank=True)
    away_winner = models.BooleanField(null=True, blank=True)

    class Meta:
        ordering = ["date"]
        indexes = [
            models.Index(fields=["date"]),
            models.Index(fields=["status_short"]),
        ]

    def __str__(self):
        return f"{self.home_team} vs {self.away_team}"