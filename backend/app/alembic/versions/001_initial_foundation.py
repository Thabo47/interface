"""Initial Veri-Fi foundation schema.

Revision ID: 001
Revises:
Create Date: 2026-12-11
"""

from collections.abc import Sequence
from uuid import UUID

from alembic import op
import sqlalchemy as sa


revision: str = "001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "roles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("description", sa.String(length=512), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint("length(code) > 0", name="ck_roles_code_not_empty"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
        sa.UniqueConstraint("name"),
    )
    op.create_index("ix_roles_code", "roles", ["code"], unique=False)

    op.create_table(
        "officers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("username", sa.String(length=128), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "length(username) > 0",
            name="ck_officers_username_not_empty",
        ),
        sa.CheckConstraint(
            "length(full_name) > 0",
            name="ck_officers_full_name_not_empty",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
        sa.UniqueConstraint("username"),
    )
    op.create_index("ix_officers_email", "officers", ["email"], unique=False)
    op.create_index("ix_officers_username", "officers", ["username"], unique=False)

    op.create_table(
        "officer_roles",
        sa.Column("officer_id", sa.Uuid(), nullable=False),
        sa.Column("role_id", sa.Uuid(), nullable=False),
        sa.Column(
            "assigned_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["officer_id"],
            ["officers.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("officer_id", "role_id"),
    )

    op.create_table(
        "document_types",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("permit_class", sa.String(length=1), nullable=True),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.String(length=512), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "field_profile_version",
            sa.String(length=64),
            nullable=False,
        ),
        sa.Column(
            "rule_profile_version",
            sa.String(length=64),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "length(code) > 0",
            name="ck_document_types_code_not_empty",
        ),
        sa.CheckConstraint(
            "category IN ('driver_license', 'vehicle_license_disc', "
            "'public_transport_permit')",
            name="ck_document_types_category",
        ),
        sa.CheckConstraint(
            "permit_class IS NULL OR permit_class IN ('A', 'B', 'C', 'D')",
            name="ck_document_types_permit_class",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index("ix_document_types_code", "document_types", ["code"])
    op.create_index(
        "ix_document_types_category",
        "document_types",
        ["category"],
    )

    op.create_table(
        "submitted_documents",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("officer_id", sa.Uuid(), nullable=False),
        sa.Column("document_type_id", sa.Uuid(), nullable=False),
        sa.Column("private_storage_ref", sa.String(length=512), nullable=False),
        sa.Column("file_hash_sha256", sa.String(length=64), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("mime_type", sa.String(length=128), nullable=False),
        sa.Column("file_size_bytes", sa.Integer(), nullable=False),
        sa.Column("page_count", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "file_size_bytes > 0",
            name="ck_submitted_documents_file_size",
        ),
        sa.CheckConstraint(
            "length(file_hash_sha256) = 64",
            name="ck_submitted_documents_file_hash",
        ),
        sa.CheckConstraint(
            "status IN ('uploaded', 'processing', 'completed', 'failed', "
            "'deleted')",
            name="ck_submitted_documents_status",
        ),
        sa.ForeignKeyConstraint(
            ["document_type_id"],
            ["document_types.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["officer_id"],
            ["officers.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("private_storage_ref"),
    )
    op.create_index(
        "ix_submitted_documents_file_hash_sha256",
        "submitted_documents",
        ["file_hash_sha256"],
    )
    op.create_index(
        "ix_submitted_documents_status",
        "submitted_documents",
        ["status"],
    )
    op.create_index(
        "ix_submitted_documents_officer_created",
        "submitted_documents",
        ["officer_id", "created_at"],
    )
    op.create_index(
        "ix_submitted_documents_document_type_created",
        "submitted_documents",
        ["document_type_id", "created_at"],
    )

    op.create_table(
        "verification_runs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("submitted_document_id", sa.Uuid(), nullable=False),
        sa.Column("officer_id", sa.Uuid(), nullable=False),
        sa.Column("correlation_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("overall_result", sa.String(length=32), nullable=True),
        sa.Column(
            "engine_profile_version",
            sa.String(length=64),
            nullable=False,
        ),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("failure_reason", sa.String(length=1024), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('queued', 'processing', 'completed', 'failed', "
            "'cancelled')",
            name="ck_verification_runs_status",
        ),
        sa.CheckConstraint(
            "overall_result IS NULL OR overall_result IN "
            "('rules_passed', 'manual_review_required', 'failed_rules', "
            "'incomplete', 'processing_failed')",
            name="ck_verification_runs_overall_result",
        ),
        sa.ForeignKeyConstraint(
            ["officer_id"],
            ["officers.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["submitted_document_id"],
            ["submitted_documents.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("correlation_id"),
    )
    op.create_index(
        "ix_verification_runs_status",
        "verification_runs",
        ["status"],
    )
    op.create_index(
        "ix_verification_runs_officer_created",
        "verification_runs",
        ["officer_id", "created_at"],
    )
    op.create_index(
        "ix_verification_runs_document_created",
        "verification_runs",
        ["submitted_document_id", "created_at"],
    )

    op.create_table(
        "ocr_runs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("verification_run_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("engine_name", sa.String(length=64), nullable=False),
        sa.Column("engine_version", sa.String(length=64), nullable=True),
        sa.Column("profile_version", sa.String(length=64), nullable=False),
        sa.Column("raw_output_ref", sa.String(length=512), nullable=True),
        sa.Column("tsv_output_ref", sa.String(length=512), nullable=True),
        sa.Column("summary_confidence", sa.Float(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.String(length=1024), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('queued', 'processing', 'completed', 'failed')",
            name="ck_ocr_runs_status",
        ),
        sa.CheckConstraint(
            "summary_confidence IS NULL OR "
            "(summary_confidence >= 0 AND summary_confidence <= 100)",
            name="ck_ocr_runs_summary_confidence",
        ),
        sa.ForeignKeyConstraint(
            ["verification_run_id"],
            ["verification_runs.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_ocr_runs_verification_run_id",
        "ocr_runs",
        ["verification_run_id"],
    )
    op.create_index("ix_ocr_runs_status", "ocr_runs", ["status"])

    op.create_table(
        "extracted_fields",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("ocr_run_id", sa.Uuid(), nullable=False),
        sa.Column("field_code", sa.String(length=128), nullable=False),
        sa.Column("raw_text", sa.String(length=2048), nullable=True),
        sa.Column("normalized_value", sa.String(length=2048), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("region_profile", sa.String(length=128), nullable=True),
        sa.Column("validation_status", sa.String(length=32), nullable=False),
        sa.Column("validation_message", sa.String(length=1024), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('extracted', 'missing', 'unreadable', 'absent', "
            "'not_applicable')",
            name="ck_extracted_fields_status",
        ),
        sa.CheckConstraint(
            "confidence IS NULL OR "
            "(confidence >= 0 AND confidence <= 100)",
            name="ck_extracted_fields_confidence",
        ),
        sa.CheckConstraint(
            "validation_status IN ('pending', 'valid', 'invalid', "
            "'not_applicable')",
            name="ck_extracted_fields_validation_status",
        ),
        sa.ForeignKeyConstraint(
            ["ocr_run_id"],
            ["ocr_runs.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_extracted_fields_ocr_field",
        "extracted_fields",
        ["ocr_run_id", "field_code"],
    )

    op.create_table(
        "verification_checks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("verification_run_id", sa.Uuid(), nullable=False),
        sa.Column("check_code", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("severity", sa.String(length=16), nullable=False),
        sa.Column("message", sa.String(length=1024), nullable=False),
        sa.Column(
            "rule_profile_version",
            sa.String(length=64),
            nullable=False,
        ),
        sa.Column("evidence_field_ids", sa.String(length=2048), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('passed', 'failed', 'manual_review', "
            "'not_applicable')",
            name="ck_verification_checks_status",
        ),
        sa.CheckConstraint(
            "severity IN ('info', 'warning', 'error')",
            name="ck_verification_checks_severity",
        ),
        sa.ForeignKeyConstraint(
            ["verification_run_id"],
            ["verification_runs.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_verification_checks_run_code",
        "verification_checks",
        ["verification_run_id", "check_code"],
    )

    op.create_table(
        "audit_events",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("officer_id", sa.Uuid(), nullable=True),
        sa.Column("action", sa.String(length=128), nullable=False),
        sa.Column("entity_type", sa.String(length=128), nullable=False),
        sa.Column("entity_id", sa.String(length=128), nullable=True),
        sa.Column("correlation_id", sa.Uuid(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("event_hash", sa.String(length=64), nullable=True),
        sa.Column("previous_event_hash", sa.String(length=64), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "length(action) > 0",
            name="ck_audit_events_action_not_empty",
        ),
        sa.ForeignKeyConstraint(
            ["officer_id"],
            ["officers.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_audit_events_action",
        "audit_events",
        ["action"],
    )
    op.create_index(
        "ix_audit_events_officer_created",
        "audit_events",
        ["officer_id", "created_at"],
    )
    op.create_index(
        "ix_audit_events_entity",
        "audit_events",
        ["entity_type", "entity_id"],
    )

    roles = sa.table(
        "roles",
        sa.column("id", sa.Uuid()),
        sa.column("code", sa.String()),
        sa.column("name", sa.String()),
        sa.column("description", sa.String()),
    )
    op.bulk_insert(
        roles,
        [
            {
                "id": UUID("00000000-0000-0000-0000-000000000001"),
                "code": "officer",
                "name": "DTT Verification Officer",
                "description": "Creates and reviews document verifications.",
            },
            {
                "id": UUID("00000000-0000-0000-0000-000000000002"),
                "code": "supervisor",
                "name": "DTT Verification Supervisor",
                "description": "Reviews escalated verification results.",
            },
            {
                "id": UUID("00000000-0000-0000-0000-000000000003"),
                "code": "auditor",
                "name": "DTT Auditor",
                "description": "Reads audit and verification records.",
            },
            {
                "id": UUID("00000000-0000-0000-0000-000000000004"),
                "code": "admin",
                "name": "Veri-Fi Administrator",
                "description": "Manages system configuration and users.",
            },
        ],
    )

    document_types = sa.table(
        "document_types",
        sa.column("id", sa.Uuid()),
        sa.column("code", sa.String()),
        sa.column("category", sa.String()),
        sa.column("permit_class", sa.String()),
        sa.column("display_name", sa.String()),
        sa.column("description", sa.String()),
        sa.column("is_active", sa.Boolean()),
        sa.column("field_profile_version", sa.String()),
        sa.column("rule_profile_version", sa.String()),
    )
    op.bulk_insert(
        document_types,
        [
            {
                "id": UUID("10000000-0000-0000-0000-000000000001"),
                "code": "driver_license",
                "category": "driver_license",
                "permit_class": None,
                "display_name": "Lesotho Driver's Licence",
                "description": "Supported document category.",
                "is_active": True,
                "field_profile_version": "unconfigured",
                "rule_profile_version": "unconfigured",
            },
            {
                "id": UUID("10000000-0000-0000-0000-000000000002"),
                "code": "vehicle_license_disc",
                "category": "vehicle_license_disc",
                "permit_class": None,
                "display_name": "Vehicle Licence Disc",
                "description": "Supported document category.",
                "is_active": True,
                "field_profile_version": "unconfigured",
                "rule_profile_version": "unconfigured",
            },
            {
                "id": UUID("10000000-0000-0000-0000-000000000003"),
                "code": "public_transport_permit_a",
                "category": "public_transport_permit",
                "permit_class": "A",
                "display_name": "Public Transport Permit A",
                "description": "Supported permit class.",
                "is_active": True,
                "field_profile_version": "unconfigured",
                "rule_profile_version": "unconfigured",
            },
            {
                "id": UUID("10000000-0000-0000-0000-000000000004"),
                "code": "public_transport_permit_b",
                "category": "public_transport_permit",
                "permit_class": "B",
                "display_name": "Public Transport Permit B",
                "description": "Supported permit class.",
                "is_active": True,
                "field_profile_version": "unconfigured",
                "rule_profile_version": "unconfigured",
            },
            {
                "id": UUID("10000000-0000-0000-0000-000000000005"),
                "code": "public_transport_permit_c",
                "category": "public_transport_permit",
                "permit_class": "C",
                "display_name": "Public Transport Permit C",
                "description": "Supported permit class.",
                "is_active": True,
                "field_profile_version": "unconfigured",
                "rule_profile_version": "unconfigured",
            },
            {
                "id": UUID("10000000-0000-0000-0000-000000000006"),
                "code": "public_transport_permit_d",
                "category": "public_transport_permit",
                "permit_class": "D",
                "display_name": "Public Transport Permit D",
                "description": "Supported permit class.",
                "is_active": True,
                "field_profile_version": "unconfigured",
                "rule_profile_version": "unconfigured",
            },
        ],
    )


def downgrade() -> None:
    op.drop_table("audit_events")
    op.drop_table("verification_checks")
    op.drop_table("extracted_fields")
    op.drop_table("ocr_runs")
    op.drop_table("verification_runs")
    op.drop_table("submitted_documents")
    op.drop_table("document_types")
    op.drop_table("officer_roles")
    op.drop_table("officers")
    op.drop_table("roles")

