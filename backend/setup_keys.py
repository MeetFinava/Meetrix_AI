"""Paste new API keys once: each is tested with its provider and saved to backend/.env.

Run:  .venv\\Scripts\\python.exe setup_keys.py
Keys are typed with hidden input and are only sent to the provider they belong to.
Press Enter to skip a provider and keep the current value.
"""

import webbrowser
from getpass import getpass
from pathlib import Path

import requests
from dotenv import set_key

ENV_PATH = Path(__file__).resolve().parent / ".env"
KEY_NAME = "meetrix-ai"


def check_groq(values: dict) -> str | None:
    response = requests.get(
        "https://api.groq.com/openai/v1/models",
        headers={"Authorization": f"Bearer {values['GROQ_API_KEY']}"},
        timeout=30,
    )
    return None if response.ok else f"Groq rejected the key (HTTP {response.status_code})."


def check_cloudflare(values: dict) -> str | None:
    response = requests.get(
        f"https://api.cloudflare.com/client/v4/accounts/{values['CLOUDFLARE_ACCOUNT_ID']}/ai/models/search",
        headers={"Authorization": f"Bearer {values['CLOUDFLARE_API_TOKEN']}"},
        params={"per_page": 1},
        timeout=30,
    )
    return None if response.ok else f"Cloudflare rejected the ID or token (HTTP {response.status_code})."


def check_huggingface(values: dict) -> str | None:
    response = requests.get(
        "https://huggingface.co/api/whoami-v2",
        headers={"Authorization": f"Bearer {values['HF_API_KEY']}"},
        timeout=30,
    )
    return None if response.ok else f"Hugging Face rejected the token (HTTP {response.status_code})."


PROVIDERS = [
    {
        "title": "Groq (required: chat and web builder, free tier)",
        "url": "https://console.groq.com/keys",
        "steps": f"Create API Key, name it '{KEY_NAME}', copy it.",
        "fields": [("GROQ_API_KEY", "Groq API key")],
        "check": check_groq,
    },
    {
        "title": "Cloudflare Workers AI (image generation, free daily allowance)",
        "url": "https://dash.cloudflare.com/?to=/:account/ai/workers-ai",
        "steps": "Choose 'Use REST API' > 'Create a Workers AI API Token', then copy the token and the Account ID.",
        "fields": [("CLOUDFLARE_ACCOUNT_ID", "Account ID"), ("CLOUDFLARE_API_TOKEN", "API token")],
        "check": check_cloudflare,
    },
    {
        "title": "Hugging Face (optional: video generation, needs paid credit)",
        "url": "https://huggingface.co/settings/tokens/new?ownUserPermissions=inference.serverless.write&tokenType=fineGrained",
        "steps": f"Name the token '{KEY_NAME}', keep 'Make calls to Inference Providers' ticked, create and copy it.",
        "fields": [("HF_API_KEY", "Hugging Face token")],
        "check": check_huggingface,
    },
]


def main() -> None:
    ENV_PATH.touch(exist_ok=True)
    open_pages = input("Open each provider's key page in your browser? [Y/n] ").strip().lower() != "n"

    for provider in PROVIDERS:
        print(f"\n== {provider['title']}\n   {provider['url']}\n   {provider['steps']}")
        if open_pages:
            webbrowser.open(provider["url"])

        while True:
            values = {name: getpass(f"   Paste {label} (Enter to skip): ").strip() for name, label in provider["fields"]}
            if not all(values.values()):
                print("   Skipped.")
                break

            try:
                problem = provider["check"](values)
            except requests.RequestException as error:
                problem = f"Could not reach the provider: {type(error).__name__}"

            if problem:
                print(f"   {problem} Try again.")
                continue

            for name, value in values.items():
                set_key(ENV_PATH, name, value, quote_mode="never")
            print("   Works. Saved to .env.")
            break

    print("\nDone. Restart the backend so it picks up the new keys.")


if __name__ == "__main__":
    main()
