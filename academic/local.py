"""Windows/Linux local evaluation only. Never open a public listener."""
import os
import sys
import subprocess
from pathlib import Path

if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    os.environ["CSTE_ENV"] = "development"
    os.environ["DATABASE_URL"] = "sqlite:///local.db"
    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True)
    from sqlalchemy import select
    from db import engine
    from schema_v1 import users
    from bootstrap import bootstrap
    from getpass import getpass
    import uvicorn

    with engine.connect() as conn:
        empty = conn.scalar(select(users.c.id).limit(1)) is None
    if empty:
        print("One-time local owner setup. Use synthetic data only.")
        login = input("Account ID (3-48 lowercase letters or digits): ").strip()
        password = getpass("Password (12-128 characters): ")
        if password != getpass("Repeat password: "):
            raise SystemExit("Passwords differ")
        bootstrap(login, password)
        del password
    print("Local API: http://127.0.0.1:8000/docs")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, proxy_headers=False, access_log=False)
