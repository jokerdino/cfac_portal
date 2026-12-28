def test_home_page(client):
    response = client.get("/")
    assert response.status_code in (200, 302)


def test_main_page_admin_user(admin_client):
    response = admin_client.get("/")
    #  print(response.location)
    response_text = response.get_data(as_text=True)

    #    response_text = response.data.decode()

    assert "Head Office only" in response_text
    assert response.status_code == 200


def test_main_page_ro_user(ro_client):
    response = ro_client.get("/")
    #  print(response.location)
    response_text = response.get_data(as_text=True)

    #    response_text = response.data.decode()

    assert "Head Office only" not in response_text
    assert "Lien" in response_text
    assert "BRS - Centralised cheque" in response_text
    assert response.status_code == 200


def test_main_page_oo_user(oo_client):
    response = oo_client.get("/")
    #  print(response.location)
    response_text = response.get_data(as_text=True)

    #    response_text = response.data.decode()

    assert "Head Office only" not in response_text
    assert "Lien" not in response_text
    assert response.status_code == 200


def test_main_page_coinsurance_hub_user(coinsurance_hub_user_client):
    response = coinsurance_hub_user_client.get("/")
    #  print(response.location)
    response_text = response.get_data(as_text=True)

    #    response_text = response.data.decode()

    assert "Head Office only" not in response_text
    assert "Lien" not in response_text
    assert response.status_code == 200


def test_main_page_ho_motor_tp_user(ho_motor_tp_user_client):
    response = ho_motor_tp_user_client.get("/")
    #  print(response.location)
    response_text = response.get_data(as_text=True)

    #    response_text = response.data.decode()

    assert "Head Office only" not in response_text
    assert "Lien" in response_text
    assert response.status_code == 200


def test_main_page_ro_motor_tp_user(ho_motor_tp_user_client):
    response = ho_motor_tp_user_client.get("/")
    #  print(response.location)
    response_text = response.get_data(as_text=True)

    #    response_text = response.data.decode()

    assert "Head Office only" not in response_text
    assert "Lien" in response_text
    assert response.status_code == 200
