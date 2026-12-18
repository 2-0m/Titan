import hashlib
import secrets
import time
from argon2 import PasswordHasher, Type
from argon2.exceptions import VerificationError
from fastapi import HTTPException
from sqlalchemy import select, delete, update
import schema_v1 as t

hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2, type=Type.ID)
dummy = hasher.hash(secrets.token_urlsafe(36))
PERMISSIONS = {
    "read",
    "accounts",
    "move",
    "appoint",
    "sessions",
    "audit",
    "units",
    "import",
    "subjects",
}


def now():
    return int(time.time())


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def check(ok, status=403, detail="denied"):
    if not ok:
        raise HTTPException(status, detail)


def one(db, table, where):
    return db.execute(select(table).where(where)).mappings().first()


def add(db, table, **kwargs):
    return db.execute(table.insert().values(**kwargs)).inserted_primary_key[0]


def log(db, actor, action, target=None, scope=None):
    add(
        db,
        t.events,
        actor=actor,
        action=action,
        target=target,
        scope=scope,
        created=now(),
    )


def revoke(db, uid):
    db.execute(
        update(t.sessions).where(t.sessions.c.user_id == uid).values(revoked=True)
    )
    db.execute(delete(t.codes).where(t.codes.c.user_id == uid))


def issue(db, uid, purpose):
    code = secrets.token_urlsafe(32)
    db.execute(delete(t.codes).where(t.codes.c.user_id == uid))
    add(
        db,
        t.codes,
        user_id=uid,
        purpose=purpose,
        digest=digest(code),
        expires=now() + (900 if purpose == "reset" else 86400),
    )
    return code


def verify(encoded, password):
    try:
        return hasher.verify(encoded or dummy, password) and bool(encoded)
    except VerificationError:
        return False


def pair(db, uid, sid=None):
    access, refresh = secrets.token_urlsafe(32), secrets.token_urlsafe(48)
    if sid is None:
        sid = add(
            db,
            t.sessions,
            user_id=uid,
            access=digest(access),
            created=now(),
            expires=now() + 600,
            deadline=now() + 604800,
            revoked=False,
        )
    else:
        db.execute(
            update(t.sessions)
            .where(t.sessions.c.id == sid)
            .values(access=digest(access), expires=now() + 600)
        )
    add(db, t.refreshes, session_id=sid, digest=digest(refresh), used=False)
    return dict(access=access, refresh=refresh, session=sid, expires_in=600)


def principal(db, request):
    auth = request.headers.get("authorization", "")
    check(
        auth.startswith("Bearer ") and len(auth) < 120, 401, "authentication_required"
    )
    s = one(db, t.sessions, t.sessions.c.access == digest(auth[7:]))
    check(s and not s.revoked and min(s.expires, s.deadline) > now(), 401, "expired")
    u = one(db, t.users, t.users.c.id == s.user_id)
    check(u.active, 401, "disabled")
    return u, s


class Policy:
    def __init__(self, db, actor):
        self.actor = actor
        self.units = {u.id: u for u in db.execute(select(t.units)).mappings()}
        self.roles = {r.id: r for r in db.execute(select(t.roles)).mappings()}
        self.assignments = {}
        self.ranks = {}
        for g in db.execute(select(t.grants)).mappings():
            self.assignments.setdefault(g.user_id, []).append(g)
            self.ranks[g.user_id] = max(
                self.ranks.get(g.user_id, 0), self.roles[g.role].rank
            )
        self.appointments = {
            a.user_id: a
            for a in db.execute(
                select(t.appointments).where(t.appointments.c.ended.is_(None))
            ).mappings()
        }
        self.mine = self.assignments.get(actor.id, [])
        self.rank = self.level(actor.id)
        self.global_admin = self.rank >= 90

    def level(self, uid):
        return max(self.ranks.get(uid, 0), 20 if uid in self.appointments else 0)

    def within(self, unit, scope):
        while unit is not None:
            if unit == scope:
                return True
            unit = self.units[unit].parent
        return False

    def allows(self, permission, unit):
        if self.global_admin:
            return True
        return any(
            self.within(unit, g.scope)
            and permission in self.roles[g.role].permissions.split(",")
            for g in self.mine
        )

    def any(self, permission):
        return self.global_admin or any(
            permission in self.roles[g.role].permissions.split(",") for g in self.mine
        )

    def visible(self, unit):
        return self.global_admin or any(self.within(unit, g.scope) for g in self.mine)

    def target(self, db, uid, permission):
        user = one(db, t.users, t.users.c.id == uid)
        check(
            user
            and uid != self.actor.id
            and self.allows(permission, user.unit)
            and self.rank > self.level(uid)
        )
        # Delegated operators cannot reset, move or disable other privileged accounts.
        if not self.global_admin and permission != "appoint":
            check(not self.assignments.get(uid))
        return user
