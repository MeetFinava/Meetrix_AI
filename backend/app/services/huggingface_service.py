"""Image generation. Cloudflare Workers AI (free daily allowance) first, Hugging Face second."""

import base64
import io
import os

import requests
from huggingface_hub import InferenceClient
from huggingface_hub.errors import HfHubHTTPError
from PIL import Image, ImageOps

CLOUDFLARE_IMAGE_MODEL = "@cf/black-forest-labs/flux-1-schnell"
DEFAULT_HF_IMAGE_MODEL = "black-forest-labs/FLUX.1-schnell"


def describe_hf_error(error: Exception) -> str:
    status = getattr(getattr(error, "response", None), "status_code", None)
    if status == 401:
        return "The Hugging Face token is invalid or expired. Run 'python setup_keys.py'."
    if status == 402:
        return (
            "This Hugging Face account has no Inference Providers credit. "
            "Buy credit or upgrade to PRO at https://huggingface.co/settings/billing."
        )
    return f"Hugging Face error: {error}"


def _to_png(image: Image.Image, width: int, height: int) -> bytes:
    fitted = ImageOps.fit(image.convert("RGB"), (width, height), Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    fitted.save(buffer, format="PNG")
    return buffer.getvalue()


def _cloudflare_image(prompt: str, account_id: str, token: str) -> Image.Image:
    response = requests.post(
        f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{CLOUDFLARE_IMAGE_MODEL}",
        headers={"Authorization": f"Bearer {token}"},
        json={"prompt": prompt[:2048], "steps": 4},
        timeout=120,
    )
    try:
        data = response.json()
    except ValueError:
        raise Exception(f"Cloudflare returned HTTP {response.status_code}: {response.text[:200]}")

    if not response.ok:
        errors = "; ".join(item.get("message", "") for item in data.get("errors", []))
        raise Exception(f"Cloudflare error (HTTP {response.status_code}): {errors or response.text[:200]}")

    encoded = data.get("result", data)["image"]
    return Image.open(io.BytesIO(base64.b64decode(encoded)))


def query_huggingface_image(prompt: str, negative_prompt=None, width=512, height=512) -> bytes:
    """Return PNG bytes of the requested size from the first configured provider."""
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    cloudflare_token = os.getenv("CLOUDFLARE_API_TOKEN")
    hf_key = os.getenv("HF_API_KEY")
    errors = []

    if account_id and cloudflare_token:
        try:
            return _to_png(_cloudflare_image(prompt, account_id, cloudflare_token), width, height)
        except Exception as error:
            errors.append(str(error))

    if hf_key:
        try:
            client = InferenceClient(provider="auto", api_key=hf_key, timeout=120)
            image = client.text_to_image(
                prompt,
                model=os.getenv("HF_IMAGE_MODEL") or DEFAULT_HF_IMAGE_MODEL,
                negative_prompt=negative_prompt or None,
                width=width,
                height=height,
            )
            return _to_png(image, width, height)
        except HfHubHTTPError as error:
            errors.append(describe_hf_error(error))
        except Exception as error:
            errors.append(f"Hugging Face error: {error}")

    if not errors:
        raise Exception(
            "No image provider is configured. Run 'python setup_keys.py' in the backend folder "
            "and add a free Cloudflare Workers AI token."
        )
    raise Exception(" | ".join(errors))
