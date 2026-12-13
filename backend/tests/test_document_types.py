from app.models.document_type import DocumentType
from tests.helpers import create_officer


SUPPORTED_CODES = {
    "driver_license",
    "vehicle_license_disc",
    "public_transport_permit_a",
    "public_transport_permit_b",
    "public_transport_permit_c",
    "public_transport_permit_d",
}


def test_document_type_retrieval(client, db_session) -> None:
    create_officer(db_session)
    for code in sorted(SUPPORTED_CODES):
        category = (
            "public_transport_permit"
            if code.startswith("public_transport_permit")
            else code
        )
        permit_class = (
            code[-1].upper()
            if category == "public_transport_permit"
            else None
        )
        db_session.add(
            DocumentType(
                code=code,
                category=category,
                permit_class=permit_class,
                display_name=code,
                description="Test document type",
                is_active=True,
                field_profile_version="unconfigured",
                rule_profile_version="unconfigured",
            ),
        )
    db_session.commit()

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "test.officer",
            "password": "StrongTestPassword123!",
        },
    )
    token = login_response.json()["access_token"]
    response = client.get(
        "/api/v1/document-types",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert {item["code"] for item in response.json()} == SUPPORTED_CODES

