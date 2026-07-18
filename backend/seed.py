"""Create a small synthetic organization and store for local demonstration."""

from datetime import datetime, timezone

from backend.app.db import SessionLocal
from backend.app.models import Organization, Store


def main() -> None:
    with SessionLocal.begin() as db:
        organization = Organization(name="Demo Coffee & Tea", created_at=datetime.now(timezone.utc))
        db.add(organization)
        db.flush()
        db.add(
            Store(
                organization_id=organization.id,
                name="Demo Central",
                timezone="Asia/Shanghai",
                currency="CNY",
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
            )
        )
    print("Synthetic demo organization and store created.")


if __name__ == "__main__":
    main()
