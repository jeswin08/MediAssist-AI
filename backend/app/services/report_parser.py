import re
from decimal import Decimal

from pydantic import BaseModel, Field

from app.ai.llm import generate
from app.ai.verifier import UNTRUSTED
from app.schemas import ReportRow

NUM = r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)"
NAME = r"[a-zA-Z][\w ()/.-]{0,55}?"
UNIT = r"[%a-zA-Zµμ][\w%/^µμ.⁹-]{0,20}"
RANGE = rf"(?:{NUM}\s*[-–—]\s*{NUM}|[<>]=?\s*{NUM})"
LINE = re.compile(rf"({NAME})\s+({NUM})\s+({UNIT})\s+(.{{1,50}})")
EMPTY = "No verified explanation available"


def in_range(value: str, reference: str) -> bool | None:
    if not re.fullmatch(NUM, value):
        return None
    n = Decimal(value)
    if match := re.fullmatch(rf"({NUM})\s*[-–—]\s*({NUM})", reference.strip()):
        lo, hi = map(Decimal, match.groups())
        return lo <= n <= hi if lo <= hi else None
    if match := re.fullmatch(rf"([<>]=?)\s*({NUM})", reference.strip()):
        op, bound = match.groups()
        x = Decimal(bound)
        return {"<": n < x, ">": n > x, "<=": n <= x, ">=": n >= x}[op]
    return None


class Fields(BaseModel):
    test: str = Field(pattern=f"^{NAME}$")
    value: str = Field(pattern=f"^{NUM}$")
    unit: str = Field(pattern=f"^{UNIT}$")
    reference_range: str = Field(max_length=50, min_length=1)


class Extract(BaseModel):
    rows: list[Fields] = Field(max_length=20)


def parse(text: str) -> list[ReportRow]:
    parsed = []
    unknown = []
    for line in text.splitlines():
        line = " ".join(line.split())
        if match := LINE.fullmatch(line):
            name, value, unit, ref = match.groups()
            parsed.append(
                Fields(test=name, value=value, unit=unit, reference_range=ref)
            )
        elif re.search(RANGE, line) and len(line) < 160 and len(unknown) < 20:
            unknown.append(line)
    if unknown:
        result = generate(
            Extract,
            UNTRUSTED
            + " Copy literal lab fields only, without interpretation. Skip uncertain lines.",
            "\n".join(unknown),
        )
        if result:
            for row in result.rows:
                if any(
                    all(v in line.split() for v in (row.value, row.unit))
                    and row.test in line
                    and row.reference_range in line
                    for line in unknown
                ):
                    parsed.append(row)
    return [
        ReportRow(
            **r.model_dump(),
            in_range=in_range(r.value, r.reference_range),
            explanation=EMPTY,
        )
        for r in parsed[:40]
    ]
