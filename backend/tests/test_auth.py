import pytest
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.dependencies import require_roles
from app.models.officer import Officer
from tests.helpers import create_officer


def test_login_and_current_officer(client, db_session) -> None:
    create_officer(db_session)

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "test.officer",
            "password": "StrongTestPassword123!",
        },
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    me_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["username"] == "test.officer"
    assert me_response.json()["roles"] == ["officer"]


def test_login_rejects_invalid_password(client, db_session) -> None:
    create_officer(db_session)
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "test.officer", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_role_restrictions(db_session) -> None:
    officer = create_officer(db_session, role_codes=("officer",))
    loaded = db_session.scalar(
        select(Officer)
        .options(selectinload(Officer.roles))
        .where(Officer.id == officer.id)
    )

    assert require_roles("officer")(loaded) is loaded
    with pytest.raises(HTTPException) as error:
        require_roles("admin")(loaded)
    assert error.value.status_code == 403

