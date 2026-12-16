from pathlib import Path
from uuid import UUID

from app.ai.llm import Unavailable
from app.ai.rag import explain
from app.core.database import SessionLocal
from app.models import Report
from app.schemas import ReportExplanation

from .documents import pages
from .report_parser import parse


def process(id: UUID) -> None:
    with SessionLocal() as db:
        record = db.get(Report, id)
        if not record:
            return
        path = Path(record.stored_path)
        db.commit()
        try:
            rows = parse("\n".join(pages(path.read_bytes(), path.suffix)))
            if not rows:
                raise ValueError()
            sources = {}
            for row in rows:
                try:
                    answer = explain(
                        db,
                        f"What does the {row.test} test measure? Define the test only.",
                    )
                except Unavailable:
                    continue
                if answer.confidence == "grounded":
                    row.explanation = answer.answer
                    row.citations = answer.citations
                    sources.update({c.url: c for c in answer.citations})
            record.explanation = ReportExplanation(
                rows=rows,
                citations=list(sources.values()),
                notice="This is not a diagnosis. Discuss results with your doctor.",
            ).model_dump(mode="json")
            record.status = "processed"
            db.commit()
        except Exception:
            db.rollback()
            if record := db.get(Report, id):
                record.status = "failed"
                record.failure_reason = "Could not read lab rows. Check the document and processing services."
                db.commit()
