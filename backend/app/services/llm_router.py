from app.services.groq_services import generate_from_groq


def generate_response(prompt: str, provider: str = "groq"):
    if provider == "groq":
        return generate_from_groq(prompt)
    raise ValueError("Currently only Groq supported")
