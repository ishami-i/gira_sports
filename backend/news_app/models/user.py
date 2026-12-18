from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("Email is required")
        user = self.model(email=self.normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("role", User.Role.CHIEF_EDITOR)
        extra.setdefault("phone_number", f"+000{User.objects.count() + 1:09d}")
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    """Site user. Logs in with email; `role` drives what they may publish."""

    class Role(models.TextChoices):
        VIEWER = "VIEWER", "Viewer"
        AUTHOR = "AUTHOR", "Author"
        EDITOR = "EDITOR", "Editor"
        CHIEF_EDITOR = "CHIEF_ED", "Chief Editor"

    name = models.CharField(max_length=250)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=16, unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.VIEWER)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.email}) - {self.role}"

    @property
    def is_viewer(self):
        return self.role == self.Role.VIEWER

    @property
    def is_author(self):
        return self.role == self.Role.AUTHOR

    @property
    def is_editor(self):
        return self.role == self.Role.EDITOR

    @property
    def is_chief_editor(self):
        return self.role == self.Role.CHIEF_EDITOR

    @property
    def can_publish_news(self):
        """Authors, editors and chief editors may write news articles."""
        return self.role in (self.Role.AUTHOR, self.Role.EDITOR, self.Role.CHIEF_EDITOR)
