from app.users.user_model import User


def create_user(
    username="testuser",
    # email_address="test@example.com",
    user_type="staff",
    password="TestPassword123!",
    ro_code="000100",
    oo_code="000100",
    reset_password=False,
    role=None,
):
    user = User(
        ro_code=ro_code,
        oo_code=oo_code,
        username=username,
        # email_address=email_address,
        user_type=user_type,
        reset_password=reset_password,
        password=password,
        role=role,
        created_by="Test",
    )

    #    user.set_password(password)

    return user
