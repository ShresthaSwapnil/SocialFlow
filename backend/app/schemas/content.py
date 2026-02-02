from typing import Optional, List
from pydantic import BaseModel


class IdeaGenerationRequest(BaseModel):
    count: int = 5  # Number of ideas to generate


class IdeaResponse(BaseModel):
    ideas: List[str]


class CaptionGenerationRequest(BaseModel):
    idea: str
    custom_instructions: Optional[str] = None


class CaptionResponse(BaseModel):
    caption: str
    hashtags: List[str]


class ImageGenerationRequest(BaseModel):
    caption: str
    style: str = "realistic"  # realistic, minimalist, vector, artistic


class ImageResponse(BaseModel):
    image_url: str
    prompt_used: str


class RegenerateRequest(BaseModel):
    type: str  # "caption" or "image"
    current_content: str
    feedback: Optional[str] = None  # User feedback for better regeneration


# Image style options
IMAGE_STYLES = {
    "realistic": "Photorealistic, natural lighting, high detail",
    "minimalist": "Clean, simple, modern design with negative space",
    "vector": "Flat design, bold colors, illustration style",
    "artistic": "Creative, painterly, abstract elements"
}
