from django.conf import settings
from django.db import models

from .article import Article


class Comment(models.Model):
    """Reader comment on a news article."""
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments")
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="comments")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Comment by {self.author.name} on {self.article.title}"
