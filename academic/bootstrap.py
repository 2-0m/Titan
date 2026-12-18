"""Local one-time bootstrap. Never pass passwords in command arguments."""

from getpass import getpass
import re
from sqlalchemy import select
from db import transaction
import schema_v1 as t
import security as sec


def bootstrap(login, password):
    if (
        not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,47}", login)
        or not 12 <= len(password) <= 128
        or not password.strip()
    ):
        raise ValueError("Invalid login or password length")
    with transaction() as db:
        if db.scalar(select(t.users.c.id).limit(1)) is not None:
            raise RuntimeError("Database already initialized")
        uid = sec.add(
            db,
            t.users,
            login=login,
            name="Owner",
            password=sec.hasher.hash(password),
            created=sec.now(),
            active=True,
        )
        rid = db.scalar(select(t.roles.c.id).where(t.roles.c.name == "Owner"))
        sec.add(db, t.grants, user_id=uid, role=rid, identity=f"{uid}:{rid}:all")
        sec.log(db, uid, "bootstrap", uid)


if __name__ == "__main__":
    login = input("Owner login: ").strip().lower()
    password = getpass("New password: ")
    if password != getpass("Repeat password: "):
        raise SystemExit("Passwords differ")
    bootstrap(login, password)
