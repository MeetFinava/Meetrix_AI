import re

from app.services.llm_router import generate_response


def strip_code_fences(text: str) -> str:
    cleaned = text.strip()
    match = re.match(r"^```[^\n]*\n(.*?)\n?```$", cleaned, re.DOTALL)
    return (match.group(1) if match else cleaned) + "\n"


def generate_file_content(
    project_name: str,
    file_path: str,
    blueprint: str,
    provider: str = "groq"
) -> str:

    instruction = f"""
You are a senior software engineer.

Project Name: {project_name}

Project Blueprint:
{blueprint}

Generate COMPLETE production-ready code for this file:

File Path:
{file_path}

Rules:
- Return ONLY code.
- No markdown.
- No explanation.
- No comments like TODO.
- Must be syntactically correct.
- Include all necessary imports.
"""

    content = generate_response(instruction, provider)

    return strip_code_fences(content)