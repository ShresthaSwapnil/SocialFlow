import httpx
from typing import Optional, Tuple
from app.core.config import get_settings
from app.schemas.content import IMAGE_STYLES

settings = get_settings()


class ImageGenerationError(Exception):
    """Raised when image generation fails."""


class ImageService:
    """Service for AI image generation using ImageRouter API."""

    def __init__(self) -> None:
        self.api_key = settings.imagerouter_api_key
        self.base_url = "https://api.imagerouter.io"
        self.endpoint = "/v1/openai/images/generations"

        if not self.api_key:
            raise ValueError("IMAGEROUTER_API_KEY is not configured")

    def _caption_to_prompt(self, caption: str, style: str) -> str:
        """Convert a caption into a high-quality image generation prompt."""
        style_instruction = IMAGE_STYLES.get(style, IMAGE_STYLES["realistic"])

        return (
            "Create a visually appealing social media image.\n"
            f"Style: {style_instruction}\n"
            f"Theme based on: {caption}\n"
            "Requirements:\n"
            "- High quality, professional look\n"
            "- Suitable for Instagram and Facebook\n"
            "- Vibrant colors\n"
            "- No text overlays\n"
            "- Nepal / Himalayan aesthetic where appropriate\n"
        )

    async def _generate_from_prompt(self, prompt: str) -> str:
        """Generate an image directly from a prepared prompt."""
        payload = {
            "model": "black-forest-labs/FLUX-2-klein-4b:free",
            "prompt": prompt,
            "quality": "auto",
            "size": "1024x1024",
            "response_format": "url",
            "output_format": "webp",
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}{self.endpoint}",
                    json=payload,
                    headers=headers,
                )

                if response.status_code != 200:
                    raise ImageGenerationError(
                        f"ImageRouter error {response.status_code}: {response.text}"
                    )

                data = response.json()
                image_url = data.get("data", [{}])[0].get("url")

                if not image_url:
                    raise ImageGenerationError("ImageRouter returned no image URL")

                return image_url

            except httpx.TimeoutException:
                raise ImageGenerationError("Image generation timed out")

            except httpx.HTTPError as e:
                raise ImageGenerationError(f"HTTP error: {str(e)}")

    async def generate_image(
        self,
        caption: str,
        style: str = "realistic",
    ) -> Tuple[str, str]:
        """
        Generate an image from a caption.

        Returns:
            (image_url, prompt_used)
        """
        prompt = self._caption_to_prompt(caption, style)
        image_url = await self._generate_from_prompt(prompt)
        return image_url, prompt

    async def regenerate_image(
        self,
        original_prompt: str,
        feedback: Optional[str] = None,
    ) -> Tuple[str, str]:
        """
        Regenerate an image from an existing prompt with optional feedback.

        Returns:
            (image_url, updated_prompt)
        """
        updated_prompt = (
            f"{original_prompt}\nAdditional requirements: {feedback}"
            if feedback
            else original_prompt
        )

        image_url = await self._generate_from_prompt(updated_prompt)
        return image_url, updated_prompt


# Singleton instance
image_service = ImageService()
