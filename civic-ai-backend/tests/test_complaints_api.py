
def complaint_payload():
    return {
        "title": "Water Leakage Near Main Road",
        "description": "Continuous water leakage near the main road.",
        "category": "WATER_LEAKAGE",
        "address": "Near Main Road, Pune, Maharashtra",
        "latitude": 18.5204,
        "longitude": 73.8567,
        "image_url": None,
    }


def test_citizen_can_create_and_view_own_complaint(
    client, create_user, auth_headers
):
    citizen = create_user("citizen1@example.com")

    headers = auth_headers(citizen)

    create_response = client.post(
        "/api/complaints/",
        json=complaint_payload(),
        headers=headers,
    )

    assert create_response.status_code == 201

    complaint = create_response.json()

    assert complaint["title"] == "Water Leakage Near Main Road"
    assert complaint["status"] == "SUBMITTED"
    assert complaint["citizen_id"] == citizen.id

    my_response = client.get(
        "/api/complaints/my",
        headers=headers,
    )

    assert my_response.status_code == 200
    assert len(my_response.json()) == 1


def test_citizen_cannot_view_all_complaints(
    client, create_user, auth_headers
):
    citizen = create_user("citizen2@example.com")

    response = client.get(
        "/api/complaints/",
        headers=auth_headers(citizen),
    )

    assert response.status_code == 403


def test_citizen_cannot_view_another_citizens_complaint(
    client, create_user, auth_headers
):
    citizen1 = create_user("citizen3@example.com")
    citizen2 = create_user("citizen4@example.com")

    create_response = client.post(
        "/api/complaints/",
        json=complaint_payload(),
        headers=auth_headers(citizen1),
    )

    complaint_id = create_response.json()["id"]

    response = client.get(
        f"/api/complaints/{complaint_id}",
        headers=auth_headers(citizen2),
    )

    assert response.status_code == 403


def test_admin_can_view_assign_and_update_complaint(
    client, create_user, auth_headers
):
    citizen = create_user("citizen5@example.com")
    admin = create_user(
        "admin@example.com",
        role=__import__(
            "app.models.enums",
            fromlist=["UserRole"]
        ).UserRole.ADMIN,
    )
    authority = create_user(
        "authority@example.com",
        role=__import__(
            "app.models.enums",
            fromlist=["UserRole"]
        ).UserRole.AUTHORITY,
    )

    create_response = client.post(
        "/api/complaints/",
        json=complaint_payload(),
        headers=auth_headers(citizen),
    )

    complaint_id = create_response.json()["id"]

    admin_headers = auth_headers(admin)

    # Admin can view all complaints
    list_response = client.get(
        "/api/complaints/",
        headers=admin_headers,
    )

    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    # Admin assigns complaint to authority
    assign_response = client.patch(
        f"/api/complaints/{complaint_id}/assign/{authority.id}",
        headers=admin_headers,
    )

    assert assign_response.status_code == 200
    assert assign_response.json()["status"] == "ASSIGNED"
    assert assign_response.json()["assigned_to_id"] == authority.id

    # Admin updates complaint status
    status_response = client.patch(
        f"/api/complaints/{complaint_id}/status",
        json={"status": "RESOLVED"},
        headers=admin_headers,
    )

    assert status_response.status_code == 200
    assert status_response.json()["status"] == "RESOLVED"
    assert status_response.json()["resolved_at"] is not None
