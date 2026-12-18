import os
from contextlib import contextmanager
from sqlalchemy import create_engine, event, text

URL = os.getenv("DATABASE_URL", "sqlite:///local.db")
PROD = os.getenv("CSTE_ENV", "production") == "production"
if os.getenv("CSTE_ENV", "production") not in ("development", "test", "production"):
    raise RuntimeError("Unknown CSTE_ENV")
if PROD and not URL.startswith("postgresql+psycopg://"):
    raise RuntimeError(
        "Production requires PostgreSQL. Set CSTE_ENV=development for local use."
    )
engine = create_engine(URL, pool_pre_ping=True, hide_parameters=True)
if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def configure(conn, _):
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=10000")


@contextmanager
def transaction():
    # Serialize policy checks with mutations, including rotation and account transfers.
    with engine.begin() as conn:
        if engine.dialect.name == "sqlite":
            conn.exec_driver_sql("BEGIN IMMEDIATE")
        else:
            conn.execute(text("SELECT pg_advisory_xact_lock(3203001)"))
        yield conn
