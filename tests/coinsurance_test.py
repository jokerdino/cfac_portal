import io


def test_coinsurance_home_page(admin_client):
    response = admin_client.get("/coinsurance/")
    assert response.status_code == 200


def test_add_coinsurance_page_requires_login(client):
    response = client.get("/coinsurance/add_entry")
    assert response.status_code in (302, 401)


def test_add_coinsurance_page_logged_in(admin_client):
    response = admin_client.get("/coinsurance/add_entry")
    assert response.status_code == 200
    assert b"Enter coinsurance confirmation details" in response.data


def test_navbar_has_correct_link(admin_client):
    response = admin_client.get("/coinsurance/")
    # This ensures the link is actually present and pointing to the right place
    assert b'href="/coinsurance/add_entry"' in response.data
    # assert b"Add new confirmation" in response.data


def test_add_coinsurance_post(admin_client):
    data = {
        "uiic_regional_code": "140000",
        "uiic_office_code": "140300",
        "payable_amount": "10000",
        "follower_company_name": "New India",
        "type_of_transaction": "Follower",
        "follower_office_code": "500500",
        # Check if your form needs these too:
        # "csrf_token": ...,
        # "other_required_field": "value"
    }

    response = admin_client.post(
        "/coinsurance/add_entry",
        data=data,
        follow_redirects=True,
    )

    # # If this fails, the print will show you the HTML error messages
    # if b"To be settled" not in response.data:
    #     print(response.get_data(as_text=True))

    assert b"To be settled" in response.data


def test_add_coinsurance_post_admin_ri_fail(admin_client):
    data = {
        "uiic_regional_code": "140000",
        "uiic_office_code": "140300",
        "payable_amount": "10000",
        "follower_company_name": "New India",
        "type_of_transaction": "Follower",
        "follower_office_code": "500500",
        "boolean_reinsurance_involved": True,
        # Check if your form needs these too:
        # "csrf_token": ...,
        # "other_required_field": "value"
    }

    response = admin_client.post(
        "/coinsurance/add_entry",
        data=data,
        follow_redirects=True,
    )

    # # If this fails, the print will show you the HTML error messages
    # if b"To be settled" not in response.data:
    #     print(response.get_data(as_text=True))
    response_text = response.get_data(as_text=True)
    print(response_text)

    assert (
        "Upload RI confirmation: Reinsurance confirmation is to be uploaded."
        in response_text
    )


def test_add_coinsurance_post_admin_ri_success(admin_client, app):
    """
    Test posting a coinsurance entry as an admin, including reinsurance (RI) fields
    and uploading the RI confirmation file.
    """

    # Form fields (update based on your actual WTForms field names)
    data = {
        "uiic_regional_code": "140000",
        "uiic_office_code": "140300",
        "payable_amount": "10000",
        "follower_company_name": "New India",
        "type_of_transaction": "Follower",
        "follower_office_code": "500500",
        "boolean_reinsurance_involved": "y",  # must be truthy to enable RI fields
        "int_ri_payable_amount": "5000",
        "int_ri_receivable_amount": "1000",
        # Include CSRF token if your form uses it
        # "csrf_token": admin_client.get('/coinsurance/add_entry').data.decode('utf-8')
    }

    # File upload for RI confirmation
    data["ri_confirmation_file"] = (
        io.BytesIO(b"Dummy RI confirmation content"),  # file content
        "ri_confirmation_test.pdf",  # filename
    )

    # Post the form
    response = admin_client.post(
        "/coinsurance/add_entry",
        data=data,
        content_type="multipart/form-data",
        follow_redirects=True,
    )

    # Decode response HTML for assertions
    response_text = response.data.decode("utf-8")

    # Check that form validation errors are not present
    assert "field is to be completed" not in response_text

    # Optional: check the uploaded file appears in the DB entry
    # You can fetch the last coinsurance record from DB and assert its RI file exists
    from app.coinsurance.coinsurance_model import Coinsurance
    from extensions import db

    with app.app_context():
        entry = db.session.scalar(
            db.select(Coinsurance).order_by(Coinsurance.id.desc())
        )
        assert entry is not None
        assert entry.ri_confirmation is not None  # file field should be populated

    # Response should be OK
    assert response.status_code == 200


def test_add_coinsurance_post_ro(ro_client):
    data = {
        "uiic_regional_code": "140000",
        "uiic_office_code": "140300",
        "payable_amount": "10000",
        "follower_company_name": "New India",
        "type_of_transaction": "Follower",
        "follower_office_code": "500500",
        # Check if your form needs these too:
        # "csrf_token": ...,
        # "other_required_field": "value"
    }

    response = ro_client.post(
        "/coinsurance/add_entry",
        data=data,
        follow_redirects=True,
    )

    # # If this fails, the print will show you the HTML error messages
    # if b"To be settled" not in response.data:
    #     print(response.get_data(as_text=True))

    assert b"To be reviewed by coinsurance hub" in response.data
