"""Add practice_id to encounters

Links each encounter to the practice (office) it occurred at, mirroring
Practitioner.practice_id. The backfill derives the practice from the
encounter's practitioner's practice so existing visits become linkable
immediately; the practice_id IS NULL guard makes the statement idempotent.

Revision ID: df26c9b0afc5
Revises: 7631e9778fb7
Create Date: 2026-12-08 18:25:37

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'df26c9b0afc5'
down_revision = '7631e9778fb7'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('encounters', sa.Column('practice_id', sa.Integer(), nullable=True))
    op.create_index(
        'idx_encounters_practice_id', 'encounters', ['practice_id']
    )
    # Backfill: an encounter's practice is its practitioner's practice.
    op.execute(
        """
        UPDATE encounters
        SET practice_id = practitioners.practice_id
        FROM practitioners
        WHERE encounters.practitioner_id = practitioners.id
          AND practitioners.practice_id IS NOT NULL
          AND encounters.practice_id IS NULL
        """
    )


def downgrade() -> None:
    op.drop_index('idx_encounters_practice_id', table_name='encounters')
    op.drop_column('encounters', 'practice_id')
