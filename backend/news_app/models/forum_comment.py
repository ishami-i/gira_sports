from django.conf import settings
from django.db import models

from .forum_post import ForumPost


class ForumComment(models.Model):
    """Reply in a forum thread (ERD: forum_post_reply)."""
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="forum_comments")
    forum_post = models.ForeignKey(ForumPost, on_delete=models.CASCADE, related_name="comments")

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Reply by {self.author.name} on {self.forum_post.title}"
