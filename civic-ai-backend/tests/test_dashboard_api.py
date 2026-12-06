
import pytest

from app.models.enums import UserRole


DASHBOARD_ENDPOINTS = [
    "/api/dashboard/overview",
    "/api/dashboard/complaints",
    "/api/dashboard/devices",
    "/api/dashboard/leakage",
    "/api/dashboard/road-inspection",
]


def test_dashboard_endpoints_admin(
    client,
    create_user,
    auth_headers,
):
    admin = create_user(
        "admin_dashboard@test.com",
        role=UserRole.ADMIN,
    )

    headers = auth_headers(admin)

    for endpoint in DASHBOARD_ENDPOINTS:
        response = client.get(
            endpoint,
            headers=headers,
        )

        assert response.status_code == 200


def test_dashboard_access_authority(
    client,
    create_user,
    auth_headers,
):
    authority = create_user(
        "authority_dashboard@test.com",
        role=UserRole.AUTHORITY,
    )

    headers = auth_headers(authority)

    response = client.get(
        "/api/dashboard/overview",
        headers=headers,
    )

    assert response.status_code == 200


def test_dashboard_access_denied_for_citizen(
    client,
    create_user,
    auth_headers,
):
    citizen = create_user(
        "citizen_dashboard@test.com",
        role=UserRole.CITIZEN,
    )

    headers = auth_headers(citizen)

    response = client.get(
        "/api/dashboard/overview",
        headers=headers,
    )

    assert response.status_code == 403


def test_dashboard_requires_authentication(client):
    response = client.get(
        "/api/dashboard/overview"
    )

    assert response.status_code == 401
