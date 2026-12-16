from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hasher, settings
from app.models import Department, KnowledgeSource, User

departments = {
    "Cardiology": "Heart and circulation",
    "Endocrinology": "Hormones and thyroid",
    "Dermatology": "Skin and hair",
    "General Medicine": "General health and routine visits",
    "Orthopedics": "Bones and joints",
    "ENT": "Ear, nose and throat",
    "Gynecology": "Reproductive health",
    "Pediatrics": "Children and infants",
    "Neurology": "Brain and nerves",
    "Gastroenterology": "Stomach and digestion",
    "Ophthalmology": "Eyes and vision",
    "Pulmonology": "Lungs and breathing",
}


def seed() -> None:
    password = settings.seed_password
    if not password or len(password.get_secret_value()) < 8:
        raise ValueError("Set SEED_PASSWORD (8+ characters)")
    with SessionLocal.begin() as db:
        for role in ("patient", "admin"):
            email = role + "@example.com"
            user = db.scalar(select(User).filter_by(email=email))
            if not user:
                user = User(
                    name="Sample " + role,
                    email=email,
                    role=role,
                    hashed_password=hasher.hash(password.get_secret_value()),
                )
                db.add(user)
                db.flush()
            if user.role != role:
                raise ValueError("Seed account role conflict")
        for i, (name, description) in enumerate(departments.items()):
            url = f"https://example.org/directory/{i}"
            if not db.scalar(select(Department).filter_by(name=name)):
                db.add(
                    Department(
                        name=name,
                        description=description,
                        keywords=description.lower().replace(" and ", " "),
                        source_title="Sample directory",
                        source_url=url,
                    )
                )
            if i < 5 and not db.scalar(select(KnowledgeSource).filter_by(url=url)):
                db.add(
                    KnowledgeSource(
                        title=name,
                        publisher="Sample clinic",
                        url=url,
                        type="Web",
                        status="failed",
                        failure_reason="Placeholder only",
                        added_by=user.id,
                    )
                )


if __name__ == "__main__":
    seed()
