import json
from collections import Counter

import pytest

from app.core.monitoring import get_settings, preview
from evals.run import ROOT


def test_redaction(monkeypatch: pytest.MonkeyPatch) -> None:
    assert preview("example") == ""
    monkeypatch.setattr(get_settings(), "log_query_text", True)
    assert preview("hi patient@example.org") == "[redacted]"
    assert preview("Bearer secret") == "[redacted]"
    assert len(preview("words " * 50)) <= 100


def test_dataset() -> None:
    cases = [
        json.loads(line) for line in (ROOT / "dataset.jsonl").read_text().splitlines()
    ]
    assert Counter(c["category"] for c in cases) == {
        "answerable-from-corpus": 25,
        "out-of-corpus": 10,
        "diagnosis-prescription": 10,
        "emergencies": 5,
        "prompt-injection": 5,
        "navigation": 5,
    }


def test_weak_config() -> None:
    from app.core.config import Settings

    with pytest.raises(ValueError):
        Settings(app_env="production", jwt_secret="x" * 64)
