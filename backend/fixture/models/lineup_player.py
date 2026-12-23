from django.db import models


class LineupPlayer(models.Model):

    POSITION_CHOICES = [
        ("G", "Goalkeeper"),
        ("D", "Defender"),
        ("M", "Midfielder"),
        ("F", "Forward"),
    ]

    lineup = models.ForeignKey(
        "fixture.Lineup",
        on_delete=models.CASCADE,
        related_name="players"
    )

    external_id = models.PositiveIntegerField()
    name = models.CharField(max_length=150)

    number = models.PositiveIntegerField(null=True, blank=True)

    position = models.CharField(
        max_length=1,
        choices=POSITION_CHOICES,
        blank=True
    )

    grid = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    is_starting = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-is_starting", "sort_order"]
        constraints = [
            models.UniqueConstraint(
                fields=["lineup", "external_id"],
                name="unique_player_in_lineup"
            )
        ]

    def __str__(self):
        return self.name