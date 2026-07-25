"""add_authentication_fields_to_users

Revision ID: 84784e508097
Revises: 35d8d4ac58eb
Create Date: 2026-07-23 18:21:06.221271

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "84784e508097"
down_revision: Union[str, Sequence[str], None] = "35d8d4ac58eb"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # Add password_hash column
    op.add_column(
        "users",
        sa.Column(
            "password_hash",
            sa.String(),
            nullable=False,
            server_default=sa.text("''")
        )
    )

    # Add is_active column
    op.add_column(
        "users",
        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true")
        )
    )

    # Add created_at column
    op.add_column(
        "users",
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now()
        )
    )

    # Remove temporary defaults for future inserts
    op.alter_column(
        "users",
        "password_hash",
        server_default=None
    )

    op.alter_column(
        "users",
        "is_active",
        server_default=None
    )

    op.alter_column(
        "users",
        "created_at",
        server_default=None
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_column("users", "created_at")
    op.drop_column("users", "is_active")
    op.drop_column("users", "password_hash")