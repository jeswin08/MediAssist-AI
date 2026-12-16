from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    HttpUrl,
    field_validator,
)

Text = Annotated[str, Field(min_length=1, max_length=300, pattern=r"\S")]
Confidence = Literal["grounded", "insufficient_sources"]


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: str = Field(min_length=8, max_length=256)


class Register(Credentials):
    name: Text


class User(BaseModel):
    id: UUID
    email: EmailStr
    name: str
    role: Literal["patient", "admin"]


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: User


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatMessage(BaseModel):
    history: list[Turn] = Field(default_factory=list, max_length=6)
    message: str = Field(min_length=1, max_length=4000, pattern=r"\S")


class Citation(BaseModel):
    title: str
    publisher: str
    url: str
    snippet: str


class Proposal(BaseModel):
    department_id: UUID
    department: str
    reason: Text
    status: Literal["draft"] = "draft"


class ChatResponse(BaseModel):
    proposed_action: Proposal | None = None
    route: str | None = None
    answer: str
    citations: list[Citation]
    confidence: Confidence
    disclaimer: str


class Record(BaseModel):
    id: UUID
    created_at: datetime


class ReportRow(BaseModel):
    citations: list[Citation] = Field(default_factory=list)
    test: str
    value: str
    unit: str
    reference_range: str
    in_range: bool | None
    explanation: str


class ReportExplanation(BaseModel):
    citations: list[Citation] = Field(default_factory=list)
    rows: list[ReportRow]
    notice: str


class Report(Record):
    failure_reason: str | None
    filename: str
    status: Literal["uploaded", "processed", "failed"]
    explanation: ReportExplanation | None


class Department(BaseModel):
    reason: str | None = None
    id: UUID
    name: str
    description: str
    source_title: str
    source_url: HttpUrl


class VisitFields(BaseModel):
    preferred_date: date
    time_window: Text
    reason: Text


class Draft(VisitFields):
    department_id: UUID

    @field_validator("preferred_date")
    @classmethod
    def upcoming(cls, v: date) -> date:
        if v < date.today():
            raise ValueError("Choose today or later")
        return v


class Appointment(VisitFields, Record):
    department: Department
    status: Literal["draft", "approved", "cancelled"]


class Source(BaseModel):
    title: Text
    publisher: Text
    url: HttpUrl
    type: Text


class KnowledgeSource(Source, Record):
    url: str
    chunk_count: int
    failure_reason: str | None
    status: str


class UsageLogEntry(Record):
    query_text: str
    confidence: Confidence
    response_ms: int
    flagged: bool


class Day(BaseModel):
    day: date
    count: int


class Topic(BaseModel):
    topic: str
    count: int


class UsageStats(BaseModel):
    total_users: int
    questions_today: int
    avg_response_ms: float
    insufficient_rate: float
    questions_per_day: list[Day]
    top_topics: list[Topic]
    flagged_count: int
    route_counts: dict[str, int]
    node_ms: dict[str, float]
    flagged_answers: list[dict[str, object]]


class Audit(Record):
    actor: UUID | None
    source_id: UUID
    action: str
