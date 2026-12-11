"""external_id: allow up to 1000 characters

Workday ids carry the job path and JSON-LD ids fall back to the posting URL; both exceed 200.

Revision ID: 0013
Revises: 0012
Create Date: 2026-11-26 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0013"
down_revision: str | Sequence[str] | None = "0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLES = (("job_sources", None), ("job_sightings", "raw"), ("job_versions", "raw"))
# dbt views on these columns block the type change; the next `dbt build` recreates them, and
# CASCADE takes the intermediate views built on top. The marts are tables and stay.
DBT_VIEWS = ("stg_app__job_sources", "stg_raw__job_sightings", "stg_raw__job_versions")


def drop_dbt_views() -> None:
    for view in DBT_VIEWS:
        op.execute(f"DROP VIEW IF EXISTS staging.{view} CASCADE")


def upgrade() -> None:
    drop_dbt_views()
    for table, schema in TABLES:
        op.alter_column(
            table,
            "external_id",
            type_=sa.String(1000),
            existing_type=sa.String(200),
            existing_nullable=False,
            schema=schema,
        )


def downgrade() -> None:
    # Fails if a longer id has been stored since; remove those rows first.
    drop_dbt_views()
    for table, schema in TABLES:
        op.alter_column(
            table,
            "external_id",
            type_=sa.String(200),
            existing_type=sa.String(1000),
            existing_nullable=False,
            schema=schema,
        )
