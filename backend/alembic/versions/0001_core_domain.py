"""create core domain schema"""

from alembic import op

from backend.app import models  # noqa: F401
from backend.app.db import Base

revision = "0001_core_domain"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    Base.metadata.create_all(op.get_bind())


def downgrade() -> None:
    Base.metadata.drop_all(op.get_bind())
