from app.announcements.announcements_model import Announcements
from extensions import db


def test_create_announcement(admin_client, url_for_app, db_session):

    url = url_for_app("announcements.add_announcement")
    data = {
        "txt_title": "Test Announcement",
        "txt_message": "This is a test announcement",
    }
    response = admin_client.post(url, data=data, follow_redirects=False)

    assert response.status_code == 302
    # Check that the final page is the view announcements page
    assert response.headers["Location"] == url_for_app(
        "announcements.view_announcements"
    )
    view_response = admin_client.get(response.headers["Location"])

    assert view_response.status_code == 200

    entry = db_session.scalar(
        db.select(Announcements).where(Announcements.txt_title == "Test Announcement")
    )

    assert entry is not None
    assert entry.txt_title == "Test Announcement"
    assert entry.txt_message == "This is a test announcement"
    assert entry.created_by == "admin001"


def test_non_admin_user_cannot_create_announcement(ro_client):

    response = ro_client.get("/announcements/add/", follow_redirects=False)

    assert response.status_code == 302


def test_announcement_list(ro_client):

    response = ro_client.get("/announcements/")

    assert response.status_code == 200


def test_announcement_requires_login(client):

    response = client.get(
        "/announcements/",
        follow_redirects=False,
    )

    assert response.status_code in (302, 401)


def test_ro_user_cannot_access_announcement_management(ro_client):

    response = ro_client.get("/announcements/add/")

    assert response.status_code == 302


def test_admin_can_access_announcement_management(admin_client):

    response = admin_client.get("/announcements/add/")

    assert response.status_code == 200


def test_add_announcements(admin_client):
    response = admin_client.get("/announcements/add/")
    assert response.status_code == 200
    assert b"Add new announcement" in response.data
