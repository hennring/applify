"""profile: drop cover letter settings and sample letters

Revision ID: 0011
Revises: 0010
Create Date: 2026-11-04 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0011"
down_revision: str | Sequence[str] | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_column("profiles", "cover_letter_bullets")
    op.drop_column("profiles", "tone")
    op.execute("DELETE FROM documents WHERE type = 'sample_letter'")


def downgrade() -> None:
    op.add_column("profiles", sa.Column("tone", sa.Text(), server_default="", nullable=False))
    op.add_column(
        "profiles",
        sa.Column(
            "cover_letter_bullets", sa.ARRAY(sa.String()), server_default="{}", nullable=False
        ),
    )
