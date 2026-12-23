from django.db import models


class LeagueSeason(models.Model):
    league = models.ForeignKey(
        "fixture.League",
        on_delete=models.CASCADE,
        related_name="seasons"
    )

    year = models.PositiveIntegerField()
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    current = models.BooleanField(default=False)

    coverage = models.JSONField(default=dict, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["league", "year"],
                name="unique_league_season"
            )
        ]

    def __str__(self):
        return f"{self.league.name} - {self.year}"