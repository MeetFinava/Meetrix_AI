"""Text-to-video through Hugging Face Inference Providers (needs paid credit), returned as GIF."""

import io
import os

import imageio.v3 as iio
import numpy as np
from huggingface_hub import InferenceClient
from PIL import Image, ImageOps

from app.services.huggingface_service import describe_hf_error

DEFAULT_VIDEO_MODEL = "Wan-AI/Wan2.2-TI2V-5B"


def _mp4_bytes_to_gif(mp4_bytes: bytes, num_frames: int, width: int, height: int, fps: int) -> bytes:
    """Sample num_frames evenly from the clip and resize them, so the GIF stays small."""
    frames = iio.imread(io.BytesIO(mp4_bytes), plugin="pyav")
    indices = np.linspace(0, len(frames) - 1, min(num_frames, len(frames))).round().astype(int)
    images = [
        ImageOps.fit(Image.fromarray(frames[i]), (width, height), Image.Resampling.LANCZOS)
        for i in indices
    ]

    buffer = io.BytesIO()
    images[0].save(
        buffer,
        format="GIF",
        save_all=True,
        append_images=images[1:],
        loop=0,
        duration=int(1000 / fps),
    )
    return buffer.getvalue()


def query_huggingface_video(
    prompt: str,
    negative_prompt: str | None = None,
    num_frames: int = 16,
    num_inference_steps: int = 25,
    guidance_scale: float = 7.5,
    width: int = 512,
    height: int = 320,
    fps: int = 8,
) -> bytes:
    key = os.getenv("HF_API_KEY")
    if not key:
        raise Exception("HF_API_KEY is not set. Run 'python setup_keys.py' in the backend folder.")

    client = InferenceClient(provider=os.getenv("HF_VIDEO_PROVIDER") or "auto", api_key=key, timeout=600)
    try:
        video = client.text_to_video(
            prompt,
            model=os.getenv("HF_VIDEO_MODEL") or DEFAULT_VIDEO_MODEL,
            negative_prompt=[negative_prompt] if negative_prompt else None,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
        )
    except Exception as error:
        raise Exception(describe_hf_error(error))

    return _mp4_bytes_to_gif(video, num_frames, width, height, fps)
