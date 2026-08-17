"""add webhook ownership

Revision ID: 968e73a2aad6
Revises: 84784e508097
Create Date: 2026-08-16 14:27:38.473247

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "968e73a2aad6"
down_revision: Union[str, Sequence[str], None] = "84784e508097"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "webhooks",
        sa.Column(
            "owner_id",
            sa.Integer(),
            nullable=True
        )
    )

    op.execute(
        sa.text(
            "UPDATE webhooks SET owner_id = 10 WHERE owner_id IS NULL"
        )
    )

    op.alter_column(
        "webhooks",
        "owner_id",
        existing_type=sa.Integer(),
        nullable=False
    )

    op.alter_column(
        "webhooks",
        "enabled",
        existing_type=sa.Boolean(),
        nullable=False
    )

    op.create_foreign_key(
        "fk_webhooks_owner_id_users",
        "webhooks",
        "users",
        ["owner_id"],
        ["id"]
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_webhooks_owner_id_users",
        "webhooks",
        type_="foreignkey"
    )

    op.alter_column(
        "webhooks",
        "enabled",
        existing_type=sa.Boolean(),
        nullable=True
    )

    op.drop_column(
        "webhooks",
        "owner_id"
    )