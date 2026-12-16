from pathlib import Path

from sqlalchemy import select

from app.ai.navigation import index_departments
from app.core.database import SessionLocal
from app.models import KnowledgeSource, User
from app.services.ingestion import ingest

ROOT = Path(__file__).resolve().parents[3] / "data" / "knowledge"


def run() -> None:
    files = sorted(ROOT.glob("*.md"))
    if not files:
        raise RuntimeError("Mount data/knowledge")
    with SessionLocal() as db:
        admin = db.scalar(
            select(User).filter_by(email="admin@example.com", role="admin")
        )
        if not admin:
            raise RuntimeError("Run seed first")
        index_departments(db)
        for path in files:
            fields = dict(
                line.split(": ", 1)
                for line in path.read_text().split("---", 2)[1].strip().splitlines()
            )
            row = db.scalar(select(KnowledgeSource).filter_by(url=fields["url"]))
            if not row:
                row = KnowledgeSource(**fields, added_by=admin.id, type="Demo")
                db.add(row)
            row.stored_path = str(path)
            db.commit()
            if not ingest(row.id):
                raise RuntimeError("Failed to index " + path.name)
    print(f"Indexed {len(files)} articles")


if __name__ == "__main__":
    run()
