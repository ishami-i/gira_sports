from django.conf import settings
from django.db import models

from .category import Category


class PostStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PENDING = "pending", "Submitted for editing"
    PUBLISHED = "published", "Published"
    ARCHIVED = "archived", "Archived"


class Article(models.Model):
    """A news article written by an author/editor."""
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    summary = models.CharField(max_length=300, blank=True, default="")
    content = models.TextField()
    status = models.CharField(max_length=20, choices=PostStatus.choices, default=PostStatus.DRAFT)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(null=True, blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="articles")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="articles")

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def __str__(self):
        return self.title
