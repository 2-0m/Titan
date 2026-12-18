"""Frozen schema for revision 0001. Use new migrations for future changes."""

from sqlalchemy import (
    Table,
    Column as C,
    Integer as I,
    String as S,
    Boolean,
    ForeignKey as FK,
    MetaData,
    UniqueConstraint as Unique,
)

meta = MetaData()


def table(name, *columns):
    return Table(name, meta, C("id", I, primary_key=True), *columns)


def ref(name, target, optional=False):
    return C(name, I, FK(target + ".id"), nullable=optional, index=True)


def string(name, length=120, unique=False):
    return C(name, S(length), nullable=False, unique=unique)


units = table(
    "units",
    ref("parent", "units", True),
    string("kind"),
    string("name"),
    string("identity", 180, True),
)
years = table("years", string("name", unique=True))
terms = table("terms", ref("year", "years"), string("name"), Unique("year", "name"))
subjects = table(
    "subjects",
    ref("term", "terms"),
    ref("unit", "units"),
    string("name"),
    Unique("term", "unit", "name"),
)
users = table(
    "users",
    string("login", 48, True),
    string("name"),
    ref("unit", "units", True),
    C("password", S(250)),
    C("active", Boolean, nullable=False),
    C("created", I, nullable=False),
)
roles = table(
    "roles",
    string("name", unique=True),
    C("rank", I, nullable=False),
    string("permissions", 500),
    C("builtin", Boolean, nullable=False),
)
grants = table(
    "grants",
    ref("user_id", "users"),
    ref("role", "roles"),
    ref("scope", "units", True),
    string("identity", 90, True),
)
appointments = table(
    "appointments",
    ref("user_id", "users"),
    ref("scope", "units"),
    C("appointed", I, nullable=False),
    C("ended", I),
)
sessions = table(
    "sessions",
    ref("user_id", "users"),
    string("access", 64, True),
    C("expires", I, nullable=False),
    C("deadline", I, nullable=False),
    C("revoked", Boolean, nullable=False),
    C("created", I, nullable=False),
)
refreshes = table(
    "refreshes",
    ref("session_id", "sessions"),
    string("digest", 64, True),
    C("used", Boolean, nullable=False),
)
codes = table(
    "codes",
    ref("user_id", "users"),
    string("digest", 64, True),
    string("purpose"),
    C("expires", I, nullable=False),
)
events = table(
    "events",
    ref("actor", "users", True),
    ref("target", "users", True),
    ref("scope", "units", True),
    string("action", 180),
    C("created", I, nullable=False),
)
limits = table(
    "limits",
    string("bucket", 64, True),
    C("expires", I, nullable=False),
    C("count", I, nullable=False),
)
previews = table(
    "previews",
    ref("actor", "users"),
    string("digest", 64, True),
    string("file_hash", 64),
    C("expires", I, nullable=False),
)
