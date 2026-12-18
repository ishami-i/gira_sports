from rest_framework.permissions import SAFE_METHODS, BasePermission


class CanModifyArticle(BasePermission):
    """
    Author: own articles only.
    Editor: own articles and articles written by authors.
    Chief editor: every article.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        u = request.user
        if not (u and u.is_authenticated):
            return False
        if u.is_chief_editor or obj.author_id == u.id:
            return u.can_publish_news
        return u.is_editor and obj.author.is_author


class IsOwnerOrChief(BasePermission):
    """Blog posts, forum posts and comments: the owner or a chief editor may change/delete."""

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        u = request.user
        return bool(u and u.is_authenticated and (obj.author_id == u.id or u.is_chief_editor))
