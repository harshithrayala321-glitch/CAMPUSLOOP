from app import app


def test_blocks_personal_email():
    client = app.test_client()
    res = client.post("/api/auth/send-otp", json={"email": "student@gmail.com"})
    assert res.status_code == 403
    assert "blocked" in res.get_json()["error"].lower()


def test_rejects_unregistered_domain():
    client = app.test_client()
    res = client.post("/api/auth/send-otp", json={"email": "student@unknowncollege.edu"})
    assert res.status_code == 403


def test_verified_flow_and_locker_pin():
    client = app.test_client()
    email = "25071a04r8@vnrvjiet.in"

    otp_res = client.post("/api/auth/send-otp", json={"email": email})
    assert otp_res.status_code == 200
    otp_code = otp_res.get_json()["dev_otp"]

    verify_res = client.post("/api/auth/verify-otp", json={"email": email, "otp": otp_code})
    assert verify_res.status_code == 200
    assert verify_res.get_json()["user"]["college"]["domain"] == "vnrvjiet.in"

    reserve_res = client.post("/api/items/item-1/reserve", json={"email": email})
    assert reserve_res.status_code == 200
    pin = reserve_res.get_json()["booking"]["pin"]
    assert 1000 <= pin <= 9999
