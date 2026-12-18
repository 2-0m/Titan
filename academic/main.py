from typing import Annotated, Literal
import re
import secrets
from fastapi import FastAPI, Request, Body, Header
from hashlib import sha256
from fastapi.openapi.utils import get_openapi
from spreadsheet import parse
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, ConfigDict, StringConstraints
from sqlalchemy import select, update, delete
from sqlalchemy.exc import IntegrityError
from db import PROD, transaction
import schema_v1 as t
import security as sec
from security import check, one, log, add, now, digest, Policy

app = FastAPI(
    title="CSTE Academic API",
    version="0.3",
    openapi_url=None if PROD else "/openapi.json",
    redoc_url=None,
)


def openapi():
    if not app.openapi_schema:
        schema = get_openapi(title=app.title, version=app.version, routes=app.routes)
        schema.setdefault("components", {})["securitySchemes"] = {
            "Session": {"type": "http", "scheme": "bearer", "bearerFormat": "opaque"}
        }
        for path, methods in schema["paths"].items():
            if path not in {"/login", "/refresh", "/redeem"}:
                for operation in methods.values():
                    operation["security"] = [{"Session": []}]
        app.openapi_schema = schema
    return app.openapi_schema


app.openapi = openapi
Login = Annotated[
    str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9._-]{2,47}$", max_length=48)
]
Password = Annotated[
    str, StringConstraints(min_length=12, max_length=128, pattern=r"\S")
]
Label = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=100,
        pattern=r"^[^\x00-\x1F\x7F]+$",
    ),
]
Id = Annotated[int, Field(strict=True, ge=1, le=2147483647)]
Token = Annotated[str, StringConstraints(min_length=40, max_length=100)]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Credentials(Model):
    login: Login
    password: Password


class Exchange(Model):
    refresh: Token


class Redeem(Model):
    code: Token
    password: Password


class Change(Model):
    current: Password
    password: Password


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({"detail": "invalid_input"}, 422)


@app.exception_handler(IntegrityError)
async def conflict(request, exc):
    return JSONResponse({"detail": "conflict"}, 409)


def limited(ip, route, maximum):
    with transaction() as db:
        bucket = digest(ip + ":" + route)
        db.execute(delete(t.limits).where(t.limits.c.expires <= now()))
        row = one(db, t.limits, t.limits.c.bucket == bucket)
        if not row:
            add(db, t.limits, bucket=bucket, count=1, expires=now() + 60)
            return False
        if row.count >= maximum:
            return True
        db.execute(
            update(t.limits).where(t.limits.c.id == row.id).values(count=row.count + 1)
        )
        return False


@app.middleware("http")
async def guard(request: Request, call_next):
    from starlette.concurrency import run_in_threadpool

    if PROD and request.url.scheme != "https":
        return JSONResponse({"detail": "https_required"}, 400)
    if request.method == "POST":
        size = request.headers.get("content-length", "0")
        cap = 1048576 if request.url.path.startswith("/admin/import") else 8192
        if (
            "transfer-encoding" in request.headers
            or not re.fullmatch("[0-9]{1,8}", size)
            or int(size) > cap
        ):
            return JSONResponse({"detail": "size"}, 413)
        kind = request.headers.get("content-type", "").split(";")[0].lower()
        expected = (
            "application/octet-stream"
            if request.url.path.startswith("/admin/import/")
            else "application/json"
        )
        if int(size) > 0 and kind != expected:
            return JSONResponse({"detail": "content_type"}, 415)
    sensitive = request.url.path in ("/login", "/redeem", "/password", "/refresh")
    if await run_in_threadpool(
        limited,
        request.client.host if request.client else "unknown",
        "auth" if sensitive else "api",
        20 if sensitive else 180,
    ):
        return JSONResponse(
            {"detail": "rate_limited"}, 429, headers={"Retry-After": "60"}
        )
    response = await call_next(request)
    if response.status_code in (403, 409) and request.url.path.startswith("/admin"):
        await run_in_threadpool(record_denial, request, response.status_code)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    if PROD:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response


def record_denial(request, status):
    # Never record submitted payloads, query strings, secrets or guessed target IDs.
    with transaction() as db:
        raw = request.headers.get("authorization", "")
        if raw.startswith("Bearer "):
            session = one(db, t.sessions, t.sessions.c.access == digest(raw[7:]))
            if (
                session
                and not session.revoked
                and min(session.deadline, session.expires) > now()
            ):
                route = getattr(request.scope.get("route"), "name", "admin")
                log(db, session.user_id, f"admin.denied:{route}:{status}")


@app.post("/login")
def login(body: Credentials):
    with transaction() as db:
        u = one(db, t.users, t.users.c.login == body.login)
        valid = sec.verify(u.password if u else None, body.password)
        if valid and u.active:
            log(db, u.id, "login", u.id, u.unit)
            return sec.pair(db, u.id)
        log(db, None, "login.denied")
    check(False, 401, "invalid_credentials")


@app.post("/refresh")
def refresh(body: Exchange):
    with transaction() as db:
        r = one(db, t.refreshes, t.refreshes.c.digest == digest(body.refresh))
        check(r, 401, "invalid_refresh")
        s = one(db, t.sessions, t.sessions.c.id == r.session_id)
        u = one(db, t.users, t.users.c.id == s.user_id)
        check(u.active and not s.revoked and s.deadline > now(), 401, "invalid_refresh")
        if not r.used:
            db.execute(
                update(t.refreshes).where(t.refreshes.c.id == r.id).values(used=True)
            )
            return sec.pair(db, u.id, s.id)
        db.execute(
            update(t.sessions).where(t.sessions.c.id == s.id).values(revoked=True)
        )
        log(db, u.id, "refresh.replay", u.id, u.unit)
    check(False, 401, "invalid_refresh")


@app.post("/redeem")
def redeem(body: Redeem):
    with transaction() as db:
        code = one(db, t.codes, t.codes.c.digest == digest(body.code))
        check(code and code.expires > now(), 400, "invalid_code")
        u = one(db, t.users, t.users.c.id == code.user_id)
        check(
            (code.purpose == "invite" and not u.password)
            or (code.purpose == "reset" and u.active),
            400,
            "invalid_code",
        )
        sec.revoke(db, u.id)
        db.execute(
            update(t.users)
            .where(t.users.c.id == u.id)
            .values(password=sec.hasher.hash(body.password), active=True)
        )
        log(db, u.id, "redeem." + code.purpose, u.id, u.unit)
        return {"ok": True, "login": u.login}


@app.post("/password")
def password(request: Request, body: Change):
    with transaction() as db:
        u, _ = sec.principal(db, request)
        check(sec.verify(u.password, body.current), 401, "wrong_password")
        check(body.password != body.current, 422, "same_password")
        db.execute(
            update(t.users)
            .where(t.users.c.id == u.id)
            .values(password=sec.hasher.hash(body.password))
        )
        sec.revoke(db, u.id)
        log(db, u.id, "password.changed", u.id, u.unit)
        return {"ok": True}


@app.post("/logout")
def logout(request: Request):
    with transaction() as db:
        u, s = sec.principal(db, request)
        db.execute(
            update(t.sessions).where(t.sessions.c.id == s.id).values(revoked=True)
        )
        log(db, u.id, "logout", u.id, u.unit)
        return {"ok": True}


def profile(p):
    u = p.actor
    return dict(
        id=u.id,
        name=u.name,
        login=u.login,
        unit=u.unit,
        admin=bool(p.mine),
        roles=["Student"] + [p.roles[g.role].name for g in p.mine],
        representative=u.id in p.appointments,
        permissions=sorted(a for a in sec.PERMISSIONS if p.any(a)),
        global_admin=p.global_admin,
    )


@app.get("/me")
def me(request: Request):
    with transaction() as db:
        u, s = sec.principal(db, request)
        return dict(profile(Policy(db, u)), session=s.id)


def admin(db, request):
    u, _ = sec.principal(db, request)
    p = Policy(db, u)
    check(p.mine)
    return p


def create_user(db, p, login, name, unit):
    check(unit in p.units and p.allows("accounts", unit))
    uid = add(
        db, t.users, login=login, name=name, unit=unit, created=now(), active=False
    )
    log(db, p.actor.id, "account.created", uid, unit)
    return uid


class Student(Model):
    login: Login
    name: Label
    unit: Id


@app.post("/admin/students")
def create(request: Request, body: Student):
    with transaction() as db:
        p = admin(db, request)
        uid = create_user(db, p, body.login, body.name, body.unit)
        return dict(id=uid, code=sec.issue(db, uid, "invite"))


class Node(Model):
    kind: Literal["stage", "shift", "section", "group", "year", "term", "subject"]
    name: Label
    parent: Id | None = None
    term: Id | None = None
    id: Id | None = None


@app.post("/admin/structure")
def structure(request: Request, body: Node):
    with transaction() as db:
        p = admin(db, request)
        name, parent, kind = body.name, body.parent, body.kind
        if kind in ("year", "term", "subject"):
            table = {"year": t.years, "term": t.terms, "subject": t.subjects}[kind]
            attrs = {}
            if kind == "subject":
                check(parent in p.units and p.allows("subjects", parent))
                check(body.term and one(db, t.terms, t.terms.c.id == body.term), 422)
                attrs = dict(unit=parent, term=body.term)
            else:
                check(p.global_admin)
                if kind == "term":
                    check(parent and one(db, t.years, t.years.c.id == parent), 422)
                    attrs = dict(year=parent)
        else:
            table = t.units
            if kind == "stage":
                check(p.global_admin and parent is None)
                check(
                    body.id or sum(x.kind == "stage" for x in p.units.values()) < 4,
                    422,
                    "stage_limit",
                )
            else:
                expected = {"shift": "stage", "section": "shift", "group": "section"}[
                    kind
                ]
                check(
                    parent in p.units
                    and p.units[parent].kind == expected
                    and p.allows("units", parent)
                )
            attrs = dict(
                parent=parent, kind=kind, identity=f"{parent}:{kind}:{name.casefold()}"
            )
        if body.id:
            old = one(db, table, table.c.id == body.id)
            check(old and all(old[k] == v for k, v in attrs.items() if k != "identity"))
            db.execute(
                update(table).where(table.c.id == body.id).values(name=name, **attrs)
            )
            key = body.id
        else:
            key = add(db, table, name=name, **attrs)
        scope = key if table is t.units else parent if table is t.subjects else None
        log(
            db,
            p.actor.id,
            f"{kind}.{'rename' if body.id else 'create'}:{key}",
            scope=scope,
        )
        return {"id": key}


class Custom(Model):
    name: Label
    permissions: list[str] = Field(min_length=1, max_length=10)


@app.post("/admin/roles")
def custom(request: Request, body: Custom):
    with transaction() as db:
        p = admin(db, request)
        check(p.global_admin)
        if set(body.permissions) & {
            "accounts",
            "sessions",
            "move",
            "appoint",
            "import",
        }:
            check("read" in body.permissions, 422, "read_required")
        check(
            set(body.permissions) <= sec.PERMISSIONS
            and all(
                r.name.casefold() != body.name.casefold() for r in p.roles.values()
            ),
            422,
        )
        key = add(
            db,
            t.roles,
            name=body.name,
            permissions=",".join(sorted(set(body.permissions))),
            rank=40,
            builtin=False,
        )
        log(db, p.actor.id, f"role.created:{key}")
        return {"id": key}


class Action(Model):
    action: Literal[
        "activate",
        "suspend",
        "invite",
        "reset",
        "transfer",
        "appoint",
        "dismiss",
        "grant",
        "revoke",
        "replace",
        "revoke_all",
    ]
    user: Id
    scope: Id | None = None
    role: Id | None = None
    grant: Id | None = None


@app.post("/admin/actions")
def action(request: Request, body: Action):
    with transaction() as db:
        p = admin(db, request)
        a, uid, scope = body.action, body.user, body.scope
        perm = {
            "appoint": "appoint",
            "dismiss": "appoint",
            "transfer": "move",
            "revoke_all": "sessions",
        }.get(a, "accounts")
        u = p.target(db, uid, perm)
        result = {"ok": True}
        detail = a
        affected = u.unit
        if a in ("grant", "revoke", "replace"):
            check(p.global_admin and u.password and (u.active or a == "revoke"))
            if a in ("revoke", "replace"):
                old = one(db, t.grants, t.grants.c.id == body.grant)
                check(old and old.user_id == uid and p.roles[old.role].rank < p.rank)
                db.execute(delete(t.grants).where(t.grants.c.id == old.id))
                detail += f":old={old.role}@{old.scope}"
            if a in ("grant", "replace"):
                role = p.roles.get(body.role)
                check(role and 0 < role.rank < p.rank)
                if role.name == "Super Admin":
                    check(scope is None)
                else:
                    check(scope in p.units)
                    if role.name == "Stage Admin":
                        check(p.units[scope].kind == "stage")
                key = add(
                    db,
                    t.grants,
                    user_id=uid,
                    role=role.id,
                    scope=scope,
                    identity=f"{uid}:{role.id}:{scope}",
                )
                detail += f":new={role.id}@{scope}"
                result["grant"] = key
            sec.revoke(db, uid)
        elif a in ("activate", "suspend"):
            check(u.password, 409, "not_enrolled")
            db.execute(
                update(t.users)
                .where(t.users.c.id == uid)
                .values(active=a == "activate")
            )
            sec.revoke(db, uid)
        elif a == "revoke_all":
            sec.revoke(db, uid)
        elif a in ("invite", "reset"):
            check(
                (a == "invite" and not u.password)
                or (a == "reset" and u.active and u.password),
                409,
            )
            result["code"] = sec.issue(db, uid, a)
        elif a == "transfer":
            check(scope in p.units and p.allows("move", scope) and scope != u.unit)
            check(not p.assignments.get(uid), 409, "remove_grants_first")
            if uid in p.appointments:
                check(p.allows("appoint", p.appointments[uid].scope))
                log(db, p.actor.id, "dismiss.transfer", uid, p.appointments[uid].scope)
            db.execute(
                update(t.appointments)
                .where(
                    t.appointments.c.user_id == uid, t.appointments.c.ended.is_(None)
                )
                .values(ended=now())
            )
            db.execute(update(t.users).where(t.users.c.id == uid).values(unit=scope))
            sec.revoke(db, uid)
            detail += f":{u.unit}->{scope}"
            affected = u.unit
        elif a == "appoint":
            check(
                u.active
                and scope in p.units
                and p.within(u.unit, scope)
                and p.allows("appoint", scope)
                and uid not in p.appointments
            )
            add(db, t.appointments, user_id=uid, scope=scope, appointed=now())
            affected = scope
        elif a == "dismiss":
            current = p.appointments.get(uid)
            check(current and p.allows("appoint", current.scope))
            db.execute(
                update(t.appointments)
                .where(t.appointments.c.id == current.id)
                .values(ended=now())
            )
            affected = current.scope
        log(db, p.actor.id, detail, uid, affected)
        return result


@app.get("/sessions")
def sessions(request: Request):
    with transaction() as db:
        u, s = sec.principal(db, request)
        return {"current": s.id, "sessions": session_rows(db, {u.id})}


def session_rows(db, ids):
    c = t.sessions.c
    return [
        dict(r)
        for r in db.execute(
            select(c.id, c.user_id, c.created, c.deadline).where(
                c.user_id.in_(ids), c.revoked.is_(False), c.deadline > now()
            )
        ).mappings()
    ]


@app.post("/sessions/{sid}/revoke")
def end_session(request: Request, sid: int):
    with transaction() as db:
        u, _ = sec.principal(db, request)
        row = one(db, t.sessions, t.sessions.c.id == sid)
        check(row)
        if row.user_id != u.id:
            target = Policy(db, u).target(db, row.user_id, "sessions")
        else:
            target = u
        db.execute(
            update(t.sessions).where(t.sessions.c.id == sid).values(revoked=True)
        )
        log(db, u.id, f"revoke_session:{sid}", target.id, target.unit)
        return {"ok": True}


@app.get("/admin")
def dashboard(request: Request, q: str = "", unit: int | None = None, offset: int = 0):
    check(0 <= offset <= 1000000 and len(q) <= 100, 422)
    with transaction() as db:
        p = admin(db, request)
        if unit is not None:
            check(unit in p.units and p.visible(unit))
        units = [
            dict(id=u.id, kind=u.kind, name=u.name, parent=u.parent)
            for u in p.units.values()
            if p.visible(u.id)
        ]
        people = []
        live = set()
        active = 0
        total = 0
        c = t.users.c
        allowed = [
            i
            for i in p.units
            if p.allows("read", i) and (unit is None or p.within(i, unit))
        ]
        query = (
            select(
                c.id,
                c.login,
                c.name,
                c.unit,
                c.active,
                c.password.is_not(None).label("enrolled"),
            )
            .where(c.unit.in_(allowed))
            .order_by(c.id)
        )
        for u in db.execute(query).mappings():
            if not u.unit or not p.allows("read", u.unit):
                continue
            if unit is not None and not p.within(u.unit, unit):
                continue
            if q.casefold() not in (u.name + " " + u.login).casefold():
                continue
            active += int(u.active)
            total += 1
            if not offset < total <= offset + 50:
                continue
            g = p.assignments.get(u.id, [])
            rep = p.appointments.get(u.id)
            people.append(
                dict(
                    id=u.id,
                    login=u.login,
                    name=u.name,
                    unit=u.unit,
                    active=u.active,
                    enrolled=u.enrolled,
                    representative=rep.scope if rep else None,
                    grants=(
                        [dict(id=i.id, role=i.role, scope=i.scope) for i in g]
                        if p.global_admin
                        else []
                    ),
                )
            )
        page = people
        for item in page:
            if (
                p.allows("sessions", item["unit"])
                and p.level(item["id"]) < p.rank
                and (p.global_admin or not p.assignments.get(item["id"]))
            ):
                live.add(item["id"])
        event_scopes = [i for i in p.units if p.allows("audit", i)]
        query = select(t.events).order_by(t.events.c.id.desc())
        if not p.global_admin:
            query = query.where(t.events.c.scope.in_(event_scopes))
        return dict(
            me=profile(p),
            units=units,
            students=page,
            total=total,
            active=active,
            roles=(
                [dict(r) for r in p.roles.values() if r.rank < p.rank and r.rank > 0]
                if p.global_admin
                else []
            ),
            sessions=session_rows(db, live),
            events=[dict(e) for e in db.execute(query.limit(100)).mappings()],
            years=[dict(y) for y in db.execute(select(t.years)).mappings()],
            terms=[dict(y) for y in db.execute(select(t.terms)).mappings()],
            subjects=[
                dict(s)
                for s in db.execute(select(t.subjects)).mappings()
                if p.visible(s.unit)
            ],
        )


@app.post("/admin/import/{mode}")
def spreadsheet(
    request: Request,
    mode: Literal["preview", "confirm"],
    workbook: Annotated[bytes, Body(media_type="application/octet-stream")],
    preview: Annotated[str | None, Header(alias="X-Preview")] = None,
):
    check(0 < len(workbook) <= 1048576, 413)
    with transaction() as db:
        p = admin(db, request)
        check(p.any("import") and p.any("accounts") and p.any("read"))
        try:
            items = [Student(**r) for r in parse(workbook)]
        except Exception:
            check(False, 422, "invalid_xlsx")
        seen = set()
        rows = []
        for i, row in enumerate(items, 2):
            check(
                row.unit in p.units
                and all(p.allows(a, row.unit) for a in ("import", "accounts", "read"))
            )
            duplicate = (
                row.login in seen
                or db.scalar(select(t.users.c.id).where(t.users.c.login == row.login))
                is not None
            )
            seen.add(row.login)
            rows.append(dict(row=i, duplicate=duplicate, **row.model_dump()))
        fingerprint = sha256(workbook).hexdigest()
        db.execute(delete(t.previews).where(t.previews.c.expires <= now()))
        if mode == "preview":
            token = secrets.token_urlsafe(32)
            add(
                db,
                t.previews,
                actor=p.actor.id,
                digest=digest(token),
                file_hash=fingerprint,
                expires=now() + 600,
            )
            log(db, p.actor.id, "import.preview")
            return dict(
                preview=token,
                rows=rows,
                duplicates=sum(int(r["duplicate"]) for r in rows),
            )
        proof = one(db, t.previews, t.previews.c.digest == digest(preview or ""))
        check(
            proof and proof.actor == p.actor.id and proof.file_hash == fingerprint,
            409,
            "preview_required",
        )
        check(not any(r["duplicate"] for r in rows), 409, "duplicates")
        db.execute(delete(t.previews).where(t.previews.c.id == proof.id))
        ids = [create_user(db, p, row.login, row.name, row.unit) for row in items]
        log(db, p.actor.id, f"import.approved:{len(ids)}")
        return {"created": ids}
