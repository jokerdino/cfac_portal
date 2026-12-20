from app.announcements.announcements_model import Announcements


def test_create_announcement(db_session, staff_user):

    announcement = Announcements(
        txt_title="Test Announcement",
        txt_message="This is a test announcement.",
        created_by=staff_user.username,
    )

    db_session.add(announcement)
    db_session.commit()

    assert announcement.id is not None
    assert announcement.txt_title == "Test Announcement"
    assert announcement.created_by == staff_user.username


def test_announcement_can_be_retrieved(db_session, staff_user):

    announcement = Announcements(
        txt_title="Test",
        txt_message="Test message",
        created_by=staff_user.username,
    )

    db_session.add(announcement)
    db_session.commit()

    result = db_session.get(Announcements, announcement.id)

    assert result is not None
    assert result.txt_title == "Test"


def test_announcement_list(authenticated_client):

    response = authenticated_client.get("/announcements/")

    assert response.status_code == 200


def test_announcement_requires_login(client):

    response = client.get(
        "/announcements/",
        follow_redirects=False,
    )

    assert response.status_code in (302, 401)


def test_ro_user_cannot_access_announcement_management(authenticated_client):

    response = authenticated_client.get("/announcements/add/")

    assert response.status_code == 404


def test_admin_can_access_announcement_management(admin_client):

    response = admin_client.get("/announcements/add/")

    assert response.status_code == 200
