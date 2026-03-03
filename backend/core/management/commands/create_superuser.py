import argparse
import sys

from sqlmodel import Session, select

from backend.config.db import engine_sync
from backend.core.models import UserModel
from backend.core.utils import PASSWORD_HASH


def create_superuser(email: str, password: str) -> None:
    superuser = UserModel(
        username=email,
        hashed_password=PASSWORD_HASH.hash(password),
        is_superuser=True,
        is_staff=True,
        is_active=True,
    )

    with Session(engine_sync) as session:
        stmt = select(UserModel).where(UserModel.username == email)
        result = session.execute(stmt)
        user = result.scalars().first()
        if not user:
            session.add(superuser)
            session.commit()
            sys.stdout.write("Superuser created\n")
        else:
            sys.stdout.write("Superuser already exists\n")

    sys.exit(0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a superuser")
    parser.add_argument("--email", required=True, help="Superuser email", type=str)
    parser.add_argument("--password", required=True, help="Superuser password", type=str)
    args = parser.parse_args()

    create_superuser(args.email, args.password)
