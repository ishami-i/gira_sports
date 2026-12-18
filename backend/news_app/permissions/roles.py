from rest_framework.permissions import BasePermission


class IsChiefEditor(BasePermission):
    """Chief editor only: user management, category management."""

    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and u.is_chief_editor)


class CanWriteNews(BasePermission):
    """Authors, editors and chief editors may create news articles. Viewers may not."""

    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and u.can_publish_news)
