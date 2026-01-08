def test_transactions_requires_login(client):
    r = client.get("/transactions", follow_redirects=False)
    # Flask-Login usually redirects to /login
    assert r.status_code in (301, 302)
    assert "/login" in r.headers["Location"]
