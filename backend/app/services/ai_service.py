import ollama
from typing import List, Optional
from app.core.config import get_settings
from app.models.brand import BrandProfile, BrandVoice, LanguagePreference

settings = get_settings()


class AIService:
    """Service for AI-powered content generation using Ollama."""

    def __init__(self):
        self.client = ollama.Client(host=settings.ollama_host)
        self.model = settings.ollama_model

    def _get_language_instruction(self, preference: str) -> str:
        """Get language instruction based on user preference."""
        if preference == LanguagePreference.NEPALI.value:
            return "Write the response in Devanagari Nepali script."
        elif preference == LanguagePreference.ROMANIZED.value:
            return "Write the response in Romanized Nepali (Nepali words using English letters, like 'Namaste', 'Dhanyabad')."
        return "Write the response in English."

    def _get_voice_instruction(self, voice: str) -> str:
        """Get tone instruction based on brand voice."""
        voice_map = {
            BrandVoice.PROFESSIONAL.value: "Use a professional, polished, and business-oriented tone.",
            BrandVoice.WITTY.value: "Use a witty, clever, and humorous tone that engages the audience.",
            BrandVoice.FRIENDLY.value: "Use a warm, friendly, and conversational tone.",
            BrandVoice.TRADITIONAL.value: "Use a respectful, cultural, and heritage-focused tone appropriate for Nepali traditions."
        }
        return voice_map.get(voice, voice_map[BrandVoice.FRIENDLY.value])

    async def generate_ideas(self, brand: BrandProfile, count: int = 5) -> List[str]:
        """Generate content ideas based on brand profile."""
        prompt = f"""You are a social media content strategist for a {brand.industry} business in Nepal called "{brand.business_name}".

Target audience: {brand.target_audience or 'General customers'}
Location: {brand.location}

Generate exactly {count} unique social media post ideas. Each idea should be:
- Relevant to the {brand.industry} industry
- Engaging for social media (Facebook/Instagram)
- Suitable for the Nepal market
- Brief (one line each)

Examples of idea types:
- Monday Motivation
- Product/Service Showcase
- Behind the Scenes
- Customer Appreciation
- Festival/Holiday Posts (Dashain, Tihar, etc.)
- Tips and Advice
- Local Culture Integration

Return ONLY the ideas as a numbered list, nothing else:
1. [idea]
2. [idea]
..."""

        response = self.client.generate(
            model=self.model,
            prompt=prompt,
            stream=False
        )
        
        # Parse the response to extract ideas
        ideas = []
        for line in response['response'].strip().split('\n'):
            line = line.strip()
            if line and line[0].isdigit():
                # Remove numbering
                idea = line.split('.', 1)[-1].strip()
                if idea:
                    ideas.append(idea)
        
        return ideas[:count]

    async def generate_caption(
        self, 
        idea: str, 
        brand: BrandProfile,
        custom_instructions: Optional[str] = None
    ) -> tuple[str, List[str]]:
        """Generate caption and hashtags for a post idea."""
        lang_instruction = self._get_language_instruction(brand.language_preference)
        voice_instruction = self._get_voice_instruction(brand.brand_voice)

        prompt = f"""You are a social media copywriter for "{brand.business_name}", a {brand.industry} business in {brand.location}, Nepal.

{voice_instruction}
{lang_instruction}

Post Idea: {idea}
Target Audience: {brand.target_audience or 'General customers'}
{f'Additional Instructions: {custom_instructions}' if custom_instructions else ''}

Write an engaging social media caption for this idea. The caption should:
- Be concise but impactful (2-4 sentences max)
- Include 1-2 relevant emojis
- Be optimized for Facebook and Instagram
- Resonate with the Nepali audience

After the caption, provide 5-8 relevant hashtags that:
- Include a mix of popular and niche tags
- Include Nepal-specific hashtags (e.g., #Nepal, #Kathmandu, #NepalFood)
- Are relevant to the {brand.industry} industry

Format your response as:
CAPTION:
[Your caption here]

HASHTAGS:
#tag1 #tag2 #tag3 ..."""

        response = self.client.generate(
            model=self.model,
            prompt=prompt,
            stream=False
        )
        
        text = response['response'].strip()
        
        # Parse caption and hashtags
        caption = ""
        hashtags = []
        
        if "CAPTION:" in text:
            parts = text.split("HASHTAGS:")
            caption_part = parts[0].replace("CAPTION:", "").strip()
            caption = caption_part
            
            if len(parts) > 1:
                hashtag_part = parts[1].strip()
                hashtags = [tag.strip() for tag in hashtag_part.split() if tag.startswith("#")]
        else:
            caption = text
        
        return caption, hashtags

    async def generate_hashtags(self, caption: str, location: str = "Nepal") -> List[str]:
        """Generate relevant hashtags for a caption."""
        prompt = f"""Generate 8-10 relevant hashtags for this social media caption from {location}:

"{caption}"

Include:
- General popular hashtags
- Nepal-specific hashtags
- Industry/topic specific hashtags

Return ONLY the hashtags separated by spaces, nothing else:
#tag1 #tag2 #tag3 ..."""

        response = self.client.generate(
            model=self.model,
            prompt=prompt,
            stream=False
        )
        
        text = response['response'].strip()
        hashtags = [tag.strip() for tag in text.split() if tag.startswith("#")]
        
        return hashtags[:10]


# Singleton instance
ai_service = AIService()
