from alembic import op
from schema_v1 import meta, roles

revision = "0001"
down_revision = None


def upgrade():
    meta.create_all(op.get_bind())
    for name, rank, perms in [
        ("Owner", 100, "*"),
        ("Super Admin", 90, "*"),
        ("Stage Admin", 60, "read,accounts,move,appoint,sessions,audit,units,import"),
        ("Representative", 20, "read"),
        ("Content Editor", 25, "subjects"),
        ("Student", 0, ""),
    ]:
        op.execute(
            roles.insert().values(name=name, rank=rank, permissions=perms, builtin=True)
        )


def downgrade():
    meta.drop_all(op.get_bind())
