"""documents: keep only the latest CV, drop certificates

Revision ID: 0012
Revises: 0011
Create Date: 2026-11-04 15:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op
from applify.config import get_settings

# revision identifiers, used by Alembic.
revision: str = "0012"
down_revision: str | Sequence[str] | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Certificates and older CVs; only each user's newest CV stays. The files are removed by
    # their stored paths only, never by listing the folder: the test suite runs this migration
    # against an empty database with the default data directory.
    connection = op.get_bind()
    removed = connection.execute(
        sa.text(
            "DELETE FROM documents WHERE id NOT IN ("
            " SELECT DISTINCT ON (user_id) id FROM documents WHERE type = 'cv'"
            " ORDER BY user_id, uploaded_at DESC, id DESC)"
            " RETURNING path"
        )
    ).scalars()
    data_dir = get_settings().data_dir
    for path in list(removed):
        (data_dir / path).unlink(missing_ok=True)


def downgrade() -> None:
    pass  # deleted documents cannot be restored
