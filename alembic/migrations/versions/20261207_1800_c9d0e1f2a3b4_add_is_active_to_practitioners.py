"""add is_active to practitioners

Revision ID: c9d0e1f2a3b4
Revises: 7631e9778fb7
Create Date: 2026-12-07 18:00:00.000000

"""

from alembic import op
import sqlalchemy as sa

revision = "c9d0e1f2a3b4"
down_revision = "7631e9778fb7"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # server_default backfills every existing row to TRUE — no data migration step.
    op.add_column(
        "practitioners",
        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true"),
        ),
    )
    # Partial index for active-only filtering — matches the reporting/sharing pattern
    # (app/models/reporting.py, app/models/sharing.py).
    op.create_index(
        "idx_practitioners_is_active",
        "practitioners",
        ["is_active"],
        postgresql_where=sa.text("is_active IS true"),
    )


def downgrade() -> None:
    op.drop_index("idx_practitioners_is_active", table_name="practitioners")
    op.drop_column("practitioners", "is_active")