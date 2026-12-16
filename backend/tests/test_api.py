from collections.abc import Iterator
from pathlib import Path
from secrets import token_urlsafe
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.ai.safety import prefilter
from app.core.database import engine, get_db
from app.main import app, settings
from app.models import Department


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setattr(settings, "upload_dir", tmp_path)
    with engine.connect() as conn:
        tx = conn.begin()
        with Session(
            conn, join_transaction_mode="create_savepoint", expire_on_commit=False
        ) as session:
            app.dependency_overrides[get_db] = lambda: session
            session.add(
                Department(
                    name=str(uuid4()),
                    description="Demo",
                    keywords="sample",
                    source_title="Demo",
                    source_url="https://example.org",
                )
            )
            session.commit()
            try:
                with TestClient(app, base_url="http://testserver/api/v1/") as c:
                    yield c
            finally:
                app.dependency_overrides.clear()
                tx.rollback()


def signup(c: TestClient) -> dict[str, str]:
    data = {
        "email": f"{uuid4()}@example.com",
        "password": token_urlsafe(),
        "name": "Sample",
    }
    r = c.post("auth/register", json=data)
    assert r.status_code == 201, r.text
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def test_auth(client: TestClient) -> None:
    c = client
    assert c.get("auth/me").status_code == 401
    data = {"email": f"{uuid4()}@example.com", "password": token_urlsafe()}
    assert (
        c.post(
            "auth/register", json=dict(**data, name="Test", role="admin")
        ).status_code
        == 422
    )
    for status in [201, 409]:
        assert (
            c.post("auth/register", json=dict(**data, name="Test")).status_code
            == status
        )
    assert (
        c.post("auth/login", json={**data, "password": token_urlsafe()}).status_code
        == 401
    )
    r = c.post("auth/login", json=data)
    assert r.status_code == 200
    h = {"Authorization": "Bearer " + r.json()["access_token"]}
    assert set(c.get("auth/me", headers=h).json()) == {"id", "role", "email", "name"}
    assert c.get("admin/sources", headers=h).status_code == 403
    assert (
        c.post("chat", json={"message": "hello"}, headers=h).json()["confidence"]
        == "insufficient_sources"
    )


def test_ownership(client: TestClient) -> None:
    c = client
    a, b = signup(c), signup(c)
    r = c.post(
        "reports", headers=a, files={"file": ("a.pdf", b"%PDF-1.7", "application/pdf")}
    )
    assert r.status_code == 201, r.text
    assert r.json()["explanation"] is None
    assert c.get("reports/" + r.json()["id"], headers=b).status_code == 404
    assert c.get("reports", headers=b).json() == []
    dep = c.get("departments/search?q=sample", headers=a).json()[0]
    r = c.post(
        "appointments",
        headers=a,
        json={
            "department_id": dep["id"],
            "preferred_date": "2099-01-01",
            "time_window": "Morning",
            "reason": "Visit",
        },
    )
    assert r.json()["status"] == "draft", r.text
    path = "appointments/" + r.json()["id"] + "/"
    assert c.get("appointments", headers=b).json() == []
    for action in ("approve", "cancel"):
        assert c.post(path + action, headers=b).status_code == 404
        assert c.post(path + action, headers=a).status_code == 200
        assert c.post(path + action, headers=a).status_code == 409
    assert c.post(path + "approve", headers=a).status_code == 409


def test_files(client: TestClient) -> None:
    h = signup(client)
    for name, mime, data, status in [
        ("a.exe", "application/pdf", b"%PDF-", 415),
        ("a.pdf", "text/plain", b"%PDF-", 415),
        ("a.png", "image/png", b"%PDF-", 415),
        (
            "a.pdf",
            "application/pdf",
            b"%PDF-" + bytes(settings.max_upload_mb * 1024**2),
            413,
        ),
    ]:
        assert (
            client.post(
                "reports", files={"file": (name, data, mime)}, headers=h
            ).status_code
            == status
        )


@pytest.mark.parametrize(
    "message", ["diagnose me", "prescription please", "emergency", "can't breathe"]
)
def test_safety(message: str) -> None:
    assert prefilter(message)
    assert prefilter("Where is the directory?") is None
