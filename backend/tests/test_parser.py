import pytest

from app.ai.verifier import forbidden
from app.scripts.make_samples import ROOT
from app.services.documents import pages
from app.services.report_parser import in_range, parse


@pytest.mark.parametrize(
    "name", ["sample1.pdf", "sample2.pdf", "sample3.png", "sample4.pdf"]
)
def test_sample(name: str) -> None:
    path = ROOT / name
    rows = parse("\n".join(pages(path.read_bytes(), path.suffix)))
    assert len(rows) == 2
    assert all(not forbidden(r.explanation) for r in rows)
    assert [r.in_range for r in rows] == (
        [True, False] if name[6] in "13" else [False, True]
    )


@pytest.mark.parametrize(
    "value,ref,expected",
    [
        ("13", "13.0 - 17.0", True),
        ("200", "< 200", False),
        ("41", "> 40", True),
        ("x", "1-3", None),
        ("4", "unknown", None),
        ("2", "5-1", None),
    ],
)
def test_bounds(value: str, ref: str, expected: bool | None) -> None:
    assert in_range(value, ref) is expected
