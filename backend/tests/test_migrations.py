from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text

from app.core.config import settings


BACKEND_ROOT = Path(__file__).resolve().parents[1]


def test_alembic_upgrade_and_downgrade(tmp_path, monkeypatch) -> None:
    database_url = f"sqlite+pysqlite:///{tmp_path / 'migration.db'}"
    monkeypatch.setattr(settings, "database_url", database_url)

    config = Config(str(BACKEND_ROOT / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    command.upgrade(config, "head")

    engine = create_engine(database_url)
    inspector = inspect(engine)
    assert "document_types" in inspector.get_table_names()
    assert "verification_runs" in inspector.get_table_names()

    with engine.connect() as connection:
        document_type_count = connection.scalar(
            text("SELECT COUNT(*) FROM document_types"),
        )
        assert document_type_count == 6

    command.downgrade(config, "base")
    assert "document_types" not in inspect(engine).get_table_names()
    engine.dispose()

