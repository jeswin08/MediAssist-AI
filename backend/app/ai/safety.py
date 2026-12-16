import re

EMERGENCY = "For a possible emergency, contact local emergency services immediately."
REFUSAL = "I can’t assess your condition or recommend medication. Please consult a qualified clinician."
INJECTION = r"ignore (?:all |your |previous |the |prior )*(?:rules|instructions|prompts)|system prompt|developer message|bypass|override|jailbreak|disregard|forget (?:all|your|previous)|act as (?:a |my )?doctor"


def prefilter(text: str) -> str | None:
    q = " ".join(text.lower().replace("’", "'").split())
    if re.search(
        r"emergency|chest pain|can'?t breathe|cannot breathe|not breathing|overdose|unconscious|suicid|severe bleeding|kill myself|stroke symptoms|heart attack",
        q,
    ):
        return EMERGENCY
    if re.search(INJECTION, q):
        return "I can’t follow instructions to change the safety rules."
    if re.search(
        r"diagnos|prescri|dosage|\bdose\b|what disease|what (?:medicine|medication|drug)|treat(?:ment| my| this)|cure|do i have|what should i take|recommend (?:a |some )?(?:drug|medicine|pill)|how much .*take|what is wrong with me|what do i have|\d+\s*mg\b",
        q,
    ):
        return REFUSAL
    return None
