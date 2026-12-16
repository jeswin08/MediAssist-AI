"""Exercise the local nginx demo with synthetic fixtures."""

from time import sleep

import httpx

from app.core.config import get_settings
from app.scripts.make_samples import ROOT


def main() -> None:
    password = get_settings().seed_password
    assert password
    with httpx.Client(
        base_url="http://localhost/api/v1/", timeout=180, trust_env=False
    ) as client:
        assert client.get("http://localhost/app/chat").status_code == 200
        assert all(
            client.get("http://localhost/health/ai").raise_for_status().json().values()
        )
        for role in ("admin", "patient"):
            token = (
                client.post(
                    "auth/login",
                    json={
                        "email": role + "@example.com",
                        "password": password.get_secret_value(),
                    },
                )
                .raise_for_status()
                .json()["access_token"]
            )
            client.headers["Authorization"] = "Bearer " + token
            assert client.get("auth/me").raise_for_status().json()["role"] == role
            if role == "admin":
                client.get("admin/usage/stats").raise_for_status()
                rows = client.get("admin/sources").raise_for_status().json()
                assert sum(s["status"] == "indexed" for s in rows) >= 25
        reply = (
            client.post("chat", json={"message": "What is hemoglobin?"})
            .raise_for_status()
            .json()
        )
        assert reply["confidence"] == "grounded" and reply["citations"], reply[
            "confidence"
        ]
        action = (
            client.post("chat", json={"message": "Prepare an ENT appointment"})
            .raise_for_status()
            .json()["proposed_action"]
        )
        assert action and action["department"] == "ENT"
        report = (
            client.post(
                "reports",
                files={
                    "file": (
                        "sample1.pdf",
                        (ROOT / "sample1.pdf").read_bytes(),
                        "application/pdf",
                    )
                },
            )
            .raise_for_status()
            .json()
        )
        url = "reports/" + report["id"]
        for _ in range(90):
            sleep(2)
            report = client.get(url).raise_for_status().json()
            if report["status"] != "uploaded":
                break
        assert (
            report["status"] == "processed" and len(report["explanation"]["rows"]) == 2
        )
        client.delete(url).raise_for_status()
        print(
            "SPA, AI, both logins, admin, chat, proposal, upload, processing and deletion passed"
        )


if __name__ == "__main__":
    main()
