def test_register_then_login(client):
    # Register
    r = client.post(
        "/register",
        data={"email": "new@example.com", "password": "pw"},
        follow_redirects=True,
    )
    assert r.status_code == 200
    assert b"Dashboard" in r.data  # your dashboard page contains this text

    # Logout
    r = client.get("/logout", follow_redirects=True)
    assert b"Login" in r.data

    # Login
    r = client.post(
        "/login",
        data={"email": "new@example.com", "password": "pw"},
        follow_redirects=True,
    )
    assert b"Dashboard" in r.data
