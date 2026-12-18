import os
import io
import secrets
from concurrent.futures import ThreadPoolExecutor

if os.getenv("CSTE_ENV") != "test" or not os.getenv("DATABASE_URL", "").endswith(
    "p03_test"
):
    raise RuntimeError("Use an isolated database named p03_test")

import pytest
from sqlalchemy import delete, select
from fastapi.testclient import TestClient
from openpyxl import Workbook
from bootstrap import bootstrap
from db import engine
from main import app
import schema_v1 as t

client = TestClient(app)
pw = secrets.token_urlsafe(22)


def post(path, token="", status=200, **data):
    r = client.post(path, json=data, headers=header(token))
    assert r.status_code == status, (path, r.status_code, r.text[:120])
    return r.json()


def header(token):
    return {"Authorization": "Bearer " + token}


def get(token, path="/me", status=200):
    r = client.get(path, headers=header(token))
    assert r.status_code == status, (path, r.status_code, r.text[:120])
    return r.json()


def login(name):
    return post("/login", login=name, password=pw)


def action(token, uid, command, status=200, **kwargs):
    return post("/admin/actions", token, status, user=uid, action=command, **kwargs)


def create(token, name, unit):
    info = post(
        "/admin/students", token, login=name, name="Synthetic " + name, unit=unit
    )
    post("/redeem", code=info["code"], password=pw)
    return info["id"]


def unit(token, kind, name, parent=None):
    return post("/admin/structure", token, kind=kind, name=name, parent=parent)["id"]


@pytest.fixture
def base():
    with engine.begin() as db:
        for table in reversed(t.meta.sorted_tables):
            if table is not t.roles:
                db.execute(delete(table))
        db.execute(delete(t.roles).where(t.roles.c.builtin.is_(False)))
    bootstrap("operator", pw)
    owner = login("operator")["access"]
    a = unit(owner, "stage", "First")
    b = unit(owner, "stage", "Second")
    am = unit(owner, "shift", "AM", a)
    section = unit(owner, "section", "Section", am)
    g = unit(owner, "group", "Group", section)
    h = unit(owner, "group", "Other", section)
    roles = {i["name"]: i["id"] for i in get(owner, "/admin")["roles"]}
    return owner, a, b, g, h, roles


def test_invitation(base):
    o, a, *_ = base
    r = post("/admin/students", o, login="learner", name="Example", unit=a)
    post("/login", status=401, login="learner", password=pw)
    post("/redeem", code=r["code"], password=pw)
    post("/redeem", status=400, code=r["code"], password=pw)
    u = login("learner")
    get(u["access"], "/admin", 403)
    post("/admin/students", u["access"], 403, name="Fake", login="fake", unit=a)
    post("/login", status=422, login="learner", password=pw, role="Owner")
    assert client.post("/register").status_code == 404
    get("bad", status=401)
    with engine.connect() as db:
        assert db.scalar(
            select(t.users.c.password).where(t.users.c.id == r["id"])
        ).startswith("$argon2id$")
        assert u["access"] not in db.scalars(select(t.sessions.c.access)).all()


def test_refresh_logout(base):
    user = login("operator")
    new = post("/refresh", refresh=user["refresh"])
    get(user["access"], status=401)
    get(new["access"])
    post("/refresh", status=401, refresh=user["refresh"])
    get(new["access"], status=401)
    other = login("operator")
    post("/logout", other["access"])
    post("/refresh", status=401, refresh=other["refresh"])


def test_parallel_rotation(base):
    refresh = login("operator")["refresh"]
    with ThreadPoolExecutor(2) as pool:
        results = list(
            pool.map(
                lambda _: client.post("/refresh", json={"refresh": refresh}), range(2)
            )
        )
    assert sorted(r.status_code for r in results) == [200, 401]
    get(next(r.json()["access"] for r in results if r.status_code == 200), status=401)


def test_stage_and_representative(base):
    o, a, b, g, h, roles = base
    admin = create(o, "manager", a)
    local = create(o, "local", g)
    remote = create(o, "remote", b)
    action(o, admin, "grant", role=roles["Stage Admin"], scope=a)
    m = login("manager")["access"]
    assert not get(m)["representative"]
    assert {i["id"] for i in get(m, "/admin")["students"]} == {admin, local}
    get(m, f"/admin?unit={b}", 403)
    action(m, remote, "suspend", 403)
    action(m, local, "transfer", 403, scope=b)
    action(m, local, "grant", 403, role=roles["Super Admin"])
    action(m, local, "appoint", scope=g)
    s = login("local")["access"]
    assert get(s)["representative"] and not get(s)["admin"]
    action(m, local, "dismiss")
    assert not get(s)["representative"]
    action(m, local, "transfer", scope=h)
    get(s, status=401)
    assert get(login("local")["access"])["unit"] == h
    assert any(e["action"] == "dismiss" for e in get(o, "/admin")["events"])


def test_group_and_session_idor(base):
    o, a, b, g, h, roles = base
    x = create(o, "editor", g)
    y = create(o, "other", h)
    rid = post(
        "/admin/roles", o, name="Helper", permissions=["read", "sessions", "accounts"]
    )["id"]
    action(o, x, "grant", role=rid, scope=g)
    m = login("editor")["access"]
    session = login("other")
    assert get(m, "/admin")["total"] == 1
    action(m, y, "reset", 403)
    post(f"/sessions/{session['session']}/revoke", m, 403)
    post("/admin/roles", m, 403, name="Attack", permissions=["read"])
    post("/admin/roles", o, 422, name="Bad", permissions=["*"])
    post(f"/sessions/{session['session']}/revoke", o)
    get(session["access"], status=401)
    assert get(o, "/admin?q=%27%20OR%201=1")["total"] == 0


def test_hierarchy(base):
    o, a, b, g, h, roles = base
    one = create(o, "one", a)
    two = create(o, "two", g)
    action(o, one, "grant", role=roles["Super Admin"])
    s = login("one")["access"]
    action(s, get(o)["id"], "suspend", 403)
    action(s, two, "grant", 403, role=roles["Super Admin"])
    old = action(s, two, "grant", role=roles["Stage Admin"], scope=a)
    access = login("two")["access"]
    action(access, one, "reset", 403)
    new = action(
        s, two, "replace", role=roles["Content Editor"], scope=g, grant=old["grant"]
    )
    get(access, status=401)
    e = login("two")["access"]
    assert get(e, "/admin")["total"] == 0
    action(s, two, "revoke", grant=new["grant"])
    get(e, status=401)
    assert not get(login("two")["access"])["admin"]


def test_recovery_and_suspension(base):
    o, a, *_ = base
    uid = create(o, "demo", a)
    old = login("demo")
    code = action(o, uid, "reset")["code"]
    action(o, uid, "suspend")
    get(old["access"], status=401)
    post("/redeem", status=400, code=code, password=pw)
    action(o, uid, "activate")
    new = secrets.token_urlsafe(18)
    post("/redeem", code=action(o, uid, "reset")["code"], password=new)
    session = post("/login", login="demo", password=new)
    post("/password", session["access"], current=new, password=pw)
    get(session["access"], status=401)
    login("demo")


def test_structure(base):
    o, a, b, g, h, roles = base
    unit(o, "stage", "Third")
    unit(o, "stage", "Fourth")
    post("/admin/structure", o, 422, kind="stage", name="Fifth")
    unit(o, "shift", "PM", a)
    yr = unit(o, "year", "Sample")
    term = unit(o, "term", "Fall", yr)
    post("/admin/structure", o, kind="subject", parent=g, term=term, name="Example")
    assert len(get(o, "/admin")["subjects"]) == 1


def test_import(base):
    o, a, b, g, h, roles = base

    def upload(rows):
        book = Workbook()
        book.active.append(["login", "name", "unit"])
        for key in rows:
            book.active.append([key, "Example", g])
        stream = io.BytesIO()
        book.save(stream)
        return stream.getvalue()

    def send(data, key=None):
        headers = dict(header(o), **{"Content-Type": "application/octet-stream"})
        if key:
            headers["X-Preview"] = key
        return client.post(
            "/admin/import/" + ("confirm" if key else "preview"),
            headers=headers,
            content=data,
        )

    bad = upload(["aaa", "aaa"])
    assert send(bad, send(bad).json()["preview"]).status_code == 409
    assert send(upload(["=1+1"])).status_code == 422
    data = upload(["aaa", "bbb"])
    proof = send(data).json()["preview"]
    assert send(bad, proof).status_code == 409
    assert get(o, "/admin")["total"] == 0
    assert len(send(data, proof).json()["created"]) == 2
    assert send(data, proof).status_code == 409
    assert send(data).json()["duplicates"] == 2


def test_rate_limit(base):
    for _ in range(19):
        post("/refresh", status=401, refresh=secrets.token_urlsafe(40))
    post("/refresh", status=429, refresh=secrets.token_urlsafe(40))


def test_expired_and_redacted(base):
    o, a, *_ = base
    r = post("/admin/students", o, login="expire", name="Example", unit=a)
    with engine.begin() as db:
        db.execute(t.codes.update().values(expires=0))
    post("/redeem", status=400, code=r["code"], password=pw)
    events = get(o, "/admin")["events"]
    assert all(r["code"] not in str(e) and pw not in str(e) for e in events)
    s = login("operator")
    with engine.begin() as db:
        db.execute(
            t.sessions.update().where(t.sessions.c.id == s["session"]).values(expires=0)
        )
    get(s["access"], status=401)
    get(post("/refresh", refresh=s["refresh"])["access"])


def test_custom_appointment_and_higher_account(base):
    o, a, b, g, h, roles = base
    manager = create(o, "manager", g)
    rep = create(o, "rep", g)
    helper = post(
        "/admin/roles",
        o,
        name="GroupHelper",
        permissions=["read", "appoint", "move", "audit"],
    )["id"]
    action(o, manager, "grant", role=helper, scope=g)
    action(o, rep, "appoint", scope=a)
    s = login("manager")["access"]
    action(s, rep, "dismiss", 403)
    action(s, rep, "transfer", 403, scope=h)
    action(o, rep, "dismiss")
    action(s, rep, "appoint", scope=g)
    assert get(login("rep")["access"])["representative"]
    action(o, manager, "suspend")
    get(s, status=401)


def test_pagination_and_oversized_input(base):
    o, a, b, g, h, roles = base
    with engine.begin() as db:
        db.execute(
            t.users.insert(),
            [
                dict(
                    name="Synthetic",
                    login=f"member{i}",
                    unit=g,
                    created=1,
                    active=False,
                )
                for i in range(56)
            ],
        )
    assert get(o, "/admin")["total"] == 56
    assert len(get(o, "/admin?offset=50")["students"]) == 6
    assert get(o, f"/admin?unit={h}")["total"] == 0
    assert client.post("/login", content=b"x" * 8193).status_code == 413
    assert (
        client.post(
            "/login", content=b"not json", headers={"Content-Type": "text/plain"}
        ).status_code
        == 415
    )


def test_openapi_and_scoped_denial_audit(base):
    o, a, b, g, h, roles = base
    schema = client.get("/openapi.json").json()
    assert schema["paths"]["/admin"]["get"]["security"] == [{"Session": []}]
    assert "security" not in schema["paths"]["/login"]["post"]
    uid = create(o, "temp", g)
    other = create(o, "outside", b)
    action(o, uid, "grant", role=roles["Stage Admin"], scope=a)
    scoped = login("temp")["access"]
    action(scoped, other, "suspend", 403)
    events = get(o, "/admin")["events"]
    assert events[0]["actor"] == uid and events[0]["action"].startswith("admin.denied")
    assert (
        events[0]["target"] is None and events[0] not in get(scoped, "/admin")["events"]
    )
