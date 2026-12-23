from django.db import models


class League(models.Model):
    external_id = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=150)
    country = models.CharField(max_length=100, blank=True)
    country_code = models.CharField(max_length=10, blank=True)
    logo = models.URLField(max_length=500, blank=True)
    flag = models.URLField(max_length=500, blank=True)

    def __str__(self):
        return self.name