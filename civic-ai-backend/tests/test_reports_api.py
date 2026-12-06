
import pytest

from app.models.enums import UserRole


REPORT_ENDPOINTS = [
    "/api/reports/complaints",
    "/api/reports/leakage",
    "/api/reports/road-inspection",
]


def test_reports_endpoints_admin(
    client,
    create_user,
    auth_headers,
):
    admin = create_user(
        "admin_reports@test.com",
        role=UserRole.ADMIN,
    )

    headers = auth_headers(admin)

    for endpoint in REPORT_ENDPOINTS:
        response = client.get(
            endpoint,
            headers=headers,
        )

        assert response.status_code == 200
        assert isinstance(response.json(), list)


def test_reports_access_authority(
    client,
    create_user,
    auth_headers,
):
    authority = create_user(
        "authority_reports@test.com",
        role=UserRole.AUTHORITY,
    )

    headers = auth_headers(authority)

    for endpoint in REPORT_ENDPOINTS:
        response = client.get(
            endpoint,
            headers=headers,
        )

        assert response.status_code == 200


def test_reports_access_denied_for_citizen(
    client,
    create_user,
    auth_headers,
):
    citizen = create_user(
        "citizen_reports@test.com",
        role=UserRole.CITIZEN,
    )

    headers = auth_headers(citizen)

    for endpoint in REPORT_ENDPOINTS:
        response = client.get(
            endpoint,
            headers=headers,
        )

        assert response.status_code == 403


def test_reports_requires_authentication(client):
    for endpoint in REPORT_ENDPOINTS:
        response = client.get(endpoint)

        assert response.status_code == 401


def test_leakage_report_status_filter(
    client,
    create_user,
    auth_headers,
):
    admin = create_user(
        "admin_leakage_filter@test.com",
        role=UserRole.ADMIN,
    )

    response = client.get(
        "/api/reports/leakage?status=ACTIVE",
        headers=auth_headers(admin),
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    for alert in response.json():
        assert alert["status"] == "ACTIVE"


def test_report_pagination_validation(
    client,
    create_user,
    auth_headers,
):
    admin = create_user(
        "admin_pagination@test.com",
        role=UserRole.ADMIN,
    )

    response = client.get(
        "/api/reports/complaints?skip=-1",
        headers=auth_headers(admin),
    )

    assert response.status_code == 422
