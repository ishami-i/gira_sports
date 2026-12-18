from django.conf import settings
from django.db import models

from .article import PostStatus


class BlogPost(models.Model):
    """Blog post written by a community member."""
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    content = models.TextField()
    status = models.CharField(max_length=20, choices=PostStatus.choices, default=PostStatus.PUBLISHED)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="blog_posts")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
