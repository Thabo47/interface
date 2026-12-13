from sqlalchemy import inspect, text

from app.core.security import hash_password, verify_password
from app.db.session import engine


def test_database_connection(database_engine) -> None:
    with database_engine.connect() as connection:
        assert connection.scalar(text("SELECT 1")) == 1


def test_password_hashing() -> None:
    password_hash = hash_password("StrongTestPassword123!")
    assert password_hash != "StrongTestPassword123!"
    assert verify_password("StrongTestPassword123!", password_hash)
    assert not verify_password("incorrect", password_hash)


def test_application_startup_and_health(client) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "veri-fi"}


def test_database_engine_can_connect() -> None:
    with engine.connect() as connection:
        assert connection.scalar(text("SELECT 1")) == 1


def test_metadata_contains_required_tables(database_engine) -> None:
    inspector = inspect(database_engine)
    table_names = set(inspector.get_table_names())
    assert {
        "officers",
        "roles",
        "officer_roles",
        "document_types",
        "submitted_documents",
        "verification_runs",
        "ocr_runs",
        "extracted_fields",
        "verification_checks",
        "audit_events",
    }.issubset(table_names)

