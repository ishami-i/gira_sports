from django.db import models


class Team(models.Model):
    external_id = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=150)
    logo = models.URLField(max_length=500, blank=True)

    def __str__(self):
        return self.name