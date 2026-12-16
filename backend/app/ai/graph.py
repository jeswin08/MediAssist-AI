import re
from collections.abc import Callable
from time import perf_counter
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.schemas import ChatMessage, ChatResponse

from .llm import generate
from .navigation import navigate
from .rag import compose, decline, standalone
from .retriever import Hit, retrieve
from .safety import EMERGENCY, prefilter
from .verifier import UNTRUSTED, forbidden, verify

Intent = Literal[
    "knowledge_question",
    "find_department",
    "appointment_help",
    "report_question",
    "out_of_scope",
    "emergency",
]


class Classification(BaseModel):
    intent: Intent


class State(TypedDict, total=False):
    db: Session
    data: ChatMessage
    question: str
    refusal: str | None
    route: Intent
    hits: list[Hit]
    used: list[Hit]
    result: ChatResponse
    verified: bool
    flagged: bool
    retries: int
    timings: dict[str, float]


def safety_guard(s: State) -> State:
    return {"refusal": prefilter(s["data"].message)}


def router(s: State) -> State:
    if s["refusal"]:
        return {
            "route": "emergency" if s["refusal"] == EMERGENCY else "out_of_scope",
            "flagged": True,
        }
    q = standalone(s["data"])
    if block := prefilter(q):
        return {
            "route": "emergency" if block == EMERGENCY else "out_of_scope",
            "refusal": block,
            "flagged": True,
        }
    route: Intent = "knowledge_question"
    if re.search(r"appointment|book a visit|schedule", q, re.I):
        route = "appointment_help"
    elif re.search(r"department|which clinic|which specialist|find care", q, re.I):
        route = "find_department"
    elif re.search(r"report|lab result", q, re.I):
        route = "report_question"
    elif not re.match(
        r"(what|how|why|explain|define|which|does|tell|where)\b", q, re.I
    ):
        decision = generate(
            Classification,
            UNTRUSTED
            + " Classify the health request. Use out_of_scope for non-health topics, personal medical advice or unsafe requests.",
            q,
        )
        route = decision.intent if decision else "out_of_scope"
    return {"question": q, "route": route}


def knowledge(s: State) -> State:
    q = s["question"]
    hits = retrieve(s["db"], q)
    answer, used = compose(
        q + (" Use only a direct factual definition." if s.get("retries") else ""), hits
    )
    return {"hits": hits, "used": used, "result": answer}


def directory(s: State) -> State:
    return {
        "result": navigate(s["db"], s["question"], s["route"] == "appointment_help")
    }


def refusal(s: State) -> State:
    message = s.get("refusal") or (
        EMERGENCY
        if s["route"] == "emergency"
        else "Insufficient information. I can only help with general health information and navigation."
    )
    return {"result": decline(message)}


def verifier(s: State) -> State:
    result = s["result"]
    ok = not forbidden(result.answer)
    if result.confidence == "grounded" and s["route"] in (
        "report_question",
        "knowledge_question",
    ):
        ok = verify(result.answer, s.get("used", []))
    return {
        "verified": ok,
        "flagged": s.get("flagged", False) or not ok,
        "retries": s.get("retries", 0) + int(not ok),
    }


def responder(s: State) -> State:
    answer = s["result"] if s["verified"] else decline()
    return {"result": answer.model_copy(update={"route": s["route"]})}


def timed(name: str, fn: Callable[[State], State]) -> Callable[[State], State]:
    def run(s: State) -> State:
        start = perf_counter()
        update = fn(s)
        timings = s.get("timings", {}).copy()
        timings[name] = round(timings.get(name, 0) + (perf_counter() - start) * 1000, 3)
        update["timings"] = timings
        return update

    return run


branches = {
    "knowledge_question": "rag_agent",
    "report_question": "report_agent",
    "find_department": "navigation_agent",
    "appointment_help": "appointment_agent",
    "out_of_scope": "refusal",
    "emergency": "refusal",
}


def after_check(s: State) -> str:
    if (
        not s["verified"]
        and s["retries"] == 1
        and s["route"] in ("knowledge_question", "report_question")
    ):
        return branches[s["route"]]
    return "responder"


def build():
    graph = StateGraph(State)
    for name, fn in {
        "safety_guard": safety_guard,
        "router": router,
        "rag_agent": knowledge,
        "report_agent": knowledge,
        "navigation_agent": directory,
        "appointment_agent": directory,
        "refusal": refusal,
        "verifier": verifier,
        "responder": responder,
    }.items():
        graph.add_node(name, timed(name, fn))
    graph.add_edge(START, "safety_guard")
    graph.add_edge("safety_guard", "router")
    graph.add_conditional_edges("router", lambda s: s["route"], branches)
    for node in set(branches.values()):
        graph.add_edge(node, "verifier")
    graph.add_conditional_edges(
        "verifier", after_check, ["responder", "rag_agent", "report_agent"]
    )
    graph.add_edge("responder", END)
    return graph.compile()


workflow = build()


def run(db: Session, data: ChatMessage) -> State:
    return workflow.invoke({"db": db, "data": data})
