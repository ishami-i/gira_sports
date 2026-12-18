from django.conf import settings
from django.db import models


class ForumPost(models.Model):
    """Discussion thread started by a community member."""
    title = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="forum_posts")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
