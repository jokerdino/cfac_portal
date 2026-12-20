from flask_login import current_user


def get_current_username() -> str | None:
    if current_user.is_authenticated:
        return current_user.username

    return None


def set_created_by(instance):
    instance.created_by = get_current_username()


def set_updated_by(instance):
    instance.updated_by = get_current_username()
