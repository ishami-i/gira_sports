from django.db import models


class SyncState(models.Model):
    """When a background sync last succeeded."""
    name = models.CharField(max_length=50, unique=True)
    last_success = models.DateTimeField()

    def __str__(self):
        return f"{self.name}: {self.last_success:%Y-%m-%d %H:%M}"