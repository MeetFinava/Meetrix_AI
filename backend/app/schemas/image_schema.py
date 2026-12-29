from pydantic import BaseModel, Field

class ImageRequest(BaseModel):
    prompt: str
    negative_prompt: str | None = None
    width: int = Field(default=512, ge=64, le=1536)
    height: int = Field(default=512, ge=64, le=1536)