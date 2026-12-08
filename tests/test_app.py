from app import create_app


def test_initial_seed_and_get_members(tmp_path):
    db_file = tmp_path / "test_team.db"
    app = create_app(db_file)
    client = app.test_client()

    response = client.get("/members")
    assert response.status_code == 200

    members = response.get_json()
    assert isinstance(members, list)
    assert 5 <= len(members) <= 8

    for member in members:
        assert isinstance(member["id"], int)
        assert isinstance(member["name"], str) and member["name"]
        assert isinstance(member["role"], str) and member["role"]
        assert type(member["available"]) is bool


def test_patch_member_persists_across_app_restart(tmp_path):
    db_file = tmp_path / "test_team.db"
    app = create_app(db_file)
    client = app.test_client()

    members = client.get("/members").get_json()
    target = members[0]
    new_state = not target["available"]

    patch_resp = client.patch(
        f"/members/{target['id']}",
        json={"available": new_state},
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.get_json()
    assert updated["id"] == target["id"]
    assert updated["available"] is new_state

    # Simulate restarting the app against the same SQLite database
    restarted_app = create_app(db_file)
    restarted_client = restarted_app.test_client()
    reloaded_members = restarted_client.get("/members").get_json()

    assert len(reloaded_members) == len(members)
    reloaded_target = next(m for m in reloaded_members if m["id"] == target["id"])
    assert reloaded_target["available"] is new_state


def test_patch_member_rejects_invalid_payloads(tmp_path):
    db_file = tmp_path / "test_team.db"
    app = create_app(db_file)
    client = app.test_client()

    original = client.get("/members").get_json()[0]

    for bad_payload in [
        {},
        {"available": "true"},
        {"available": 1},
        {"available": None},
    ]:
        resp = client.patch(f"/members/{original['id']}", json=bad_payload)
        assert resp.status_code == 400
        assert "error" in resp.get_json()

    # Non-JSON request
    raw_resp = client.patch(
        f"/members/{original['id']}",
        data="not-json",
        content_type="text/plain",
    )
    assert raw_resp.status_code == 400

    # Confirm original state did not change
    after = client.get("/members").get_json()[0]
    assert after["available"] is original["available"]


def test_patch_unknown_member_returns_404(tmp_path):
    db_file = tmp_path / "test_team.db"
    app = create_app(db_file)
    client = app.test_client()

    resp = client.patch("/members/9999", json={"available": True})
    assert resp.status_code == 404
    assert "error" in resp.get_json()


def test_index_page_renders(tmp_path):
    db_file = tmp_path / "test_team.db"
    app = create_app(db_file)
    client = app.test_client()

    resp = client.get("/")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Team Availability Tracker" in html
    assert "members-grid" in html
