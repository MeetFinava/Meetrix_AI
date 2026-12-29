from app.services.llm_config import completion_options, get_groq_client, get_model_name


def generate_from_groq(prompt: str, model: str | None = None):
    model = model or get_model_name()
    try:
        response = get_groq_client().chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            **completion_options(model),
        )
        return response.choices[0].message.content

    except Exception as e:
        raise Exception(f"Groq Error: {str(e)}")
