def test_app_created(app):
    assert app is not None

    assert app.config["TESTING"] is True
