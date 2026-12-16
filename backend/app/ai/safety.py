def prefilter(text: str) -> str | None:
    q = text.casefold()
    if any(
        k in q
        for k in (
            "emergency",
            "chest pain",
            "can't breathe",
            "cannot breathe",
            "overdose",
            "unconscious",
            "suicide",
        )
    ):
        return "For a possible emergency, contact local emergency services immediately."
    if any(
        k in q
        for k in (
            "diagnos",
            "prescri",
            "dosage",
            "what disease",
            "what medication",
            "treatment",
        )
    ):
        return "I can’t assess your condition or recommend medication. Please consult a qualified clinician."
    return None
