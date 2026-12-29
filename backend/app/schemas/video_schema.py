from pydantic import BaseModel, Field
from typing import Optional

class VideoRequest(BaseModel):
    prompt: str
    negative_prompt: Optional[str] = None
    num_frames: int = Field(default=16, ge=1, le=64)          # Number of video frames (16 = ~2s at 8fps)
    num_inference_steps: int = 25  # Quality vs speed (higher = better but slower)
    guidance_scale: float = 7.5   # How closely to follow the prompt
    width: int = Field(default=512, ge=64, le=1024)
    height: int = Field(default=320, ge=64, le=1024)
    fps: int = Field(default=8, ge=1, le=30)                 # Frames per second for output GIF/video
