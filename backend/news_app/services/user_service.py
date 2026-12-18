from news_app.models import User


def set_user_role(user, role):
    user.role = role
    user.save(update_fields=["role"])
    return user
