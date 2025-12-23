"""Gemini service for generating persona buckets with structured outputs."""
import os
import json
import asyncio
from typing import Optional
import google.generativeai as genai
from schemas import SiteAnalysis
from PIL import Image


class GeminiService:
    """Service for interacting with Google Gemini API using structured outputs."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini service.
        
        Args:
            api_key: Gemini API key. If None, will use GEMINI_API_KEY env var.
        """
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Gemini API key is required. Set GEMINI_API_KEY environment variable.")
        
        genai.configure(api_key=api_key)
        # Use gemini-2.5-flash (latest and most capable)
        self.model_name = 'models/gemini-2.5-flash'
        self.model = genai.GenerativeModel(self.model_name)
        print(f"Using {self.model_name}")
    
    def _generate_personas_sync(self, website_content: str, url: str) -> SiteAnalysis:
        """
        Generate 3 distinct persona buckets based on website analysis.
        
        Args:
            website_content: Scraped content from the website
            url: Original URL of the website
            
        Returns:
            SiteAnalysis with business model and 3 persona buckets
        """
        prompt = f"""Analyze the following website content and generate 3 distinct user persona buckets with specific UI/UX design recommendations.

Website URL: {url}

Website Content:
{website_content[:8000]}

Your task:
1. Identify the business model (e.g., SaaS, E-commerce, Content Platform, B2B Service, etc.)
2. Summarize the target audience
3. Create 3 distinct persona buckets that represent different user segments. Each persona should have:
   - A descriptive name
   - A detailed description of who they are and what they need
   - Their likely referrer/traffic source (e.g., LinkedIn, Instagram, Google Search, Direct, etc.)
   - A complete design system with:
     * Primary color (hex code) that matches their preferences
     * Font style (Serif, Sans-serif, Monospace, Rounded Sans, etc.)
     * Layout density (Compact, Spacious, or Masonry)
     * Border radius (0px, 8px, 20px, etc.)
   - Copy tweaks (key messaging changes for their persona, e.g., hero_headline, CTA text, etc.)

Make sure the 3 personas are meaningfully different from each other - they should represent distinct user segments with different needs, preferences, and likely sources of traffic.

Return the response as a valid JSON object matching this exact structure:
{{
  "business_model": "string",
  "target_audience_summary": "string",
  "buckets": [
    {{
      "name": "string",
      "description": "string",
      "likely_referrer": "string",
      "design_system": {{
        "primary_color": "string (hex code)",
        "font_style": "string",
        "layout_density": "string",
        "border_radius": "string"
      }},
      "copy_tweaks": {{
        "key": "value"
      }}
    }}
  ]
}}

Ensure you return exactly 3 buckets in the buckets array.
"""
        
        try:
            # Use Gemini's structured output with JSON schema
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=4000,  # Increased to ensure complete JSON
                    response_mime_type="application/json"
                )
            )
            
            # Parse the JSON response
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
            
            # Try to fix common JSON issues
            # Remove any trailing incomplete JSON
            try:
                # Find the last complete JSON object
                brace_count = 0
                last_valid_pos = len(response_text)
                for i, char in enumerate(response_text):
                    if char == '{':
                        brace_count += 1
                    elif char == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            last_valid_pos = i + 1
                
                if last_valid_pos < len(response_text):
                    response_text = response_text[:last_valid_pos]
            except Exception:
                pass
            
            # Parse JSON and validate with Pydantic
            try:
                data = json.loads(response_text)
            except json.JSONDecodeError as json_error:
                # Try to fix common JSON issues
                # Remove any trailing commas or incomplete strings
                import re
                # Remove trailing commas before closing braces/brackets
                response_text = re.sub(r',(\s*[}\]])', r'\1', response_text)
                # Try parsing again
                try:
                    data = json.loads(response_text)
                except json.JSONDecodeError:
                    raise Exception(f"Failed to parse JSON response from Gemini: {str(json_error)}\nResponse (first 1000 chars): {response_text[:1000]}")
            
            site_analysis = SiteAnalysis(**data)
            
            # Validate that we have exactly 3 buckets
            if len(site_analysis.buckets) != 3:
                raise ValueError(f"Expected 3 persona buckets, got {len(site_analysis.buckets)}")
            
            return site_analysis
            
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON response from Gemini: {str(e)}\nResponse: {response_text[:500]}")
        except Exception as e:
            raise Exception(f"Failed to generate personas: {str(e)}")
    
    async def generate_personas(self, website_content: str, url: str) -> SiteAnalysis:
        """
        Generate 3 distinct persona buckets based on website analysis (async wrapper).
        
        Args:
            website_content: Scraped content from the website
            url: Original URL of the website
            
        Returns:
            SiteAnalysis with business model and 3 persona buckets
        """
        # Run the sync method in an executor to make it async-compatible
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self._generate_personas_sync,
            website_content,
            url
        )
    
    def _generate_personas_from_screenshot_sync(self, screenshot_path: str, url: str) -> SiteAnalysis:
        """
        Generate 3 distinct persona buckets based on screenshot analysis using Vision API.
        
        Args:
            screenshot_path: Path to the screenshot image
            url: Original URL of the website
            
        Returns:
            SiteAnalysis with business model and 3 persona buckets
        """
        try:
            # Load the image
            image = Image.open(screenshot_path)
            
            prompt = f"""Analyze this website screenshot and generate 3 distinct user persona buckets with specific UI/UX design recommendations.

Website URL: {url}

Your task:
1. Identify the business model by analyzing the visual design, layout, content, and overall structure
2. Summarize the target audience based on visual cues, design style, and content
3. Create 3 distinct persona buckets that represent different user segments. Each persona should have:
   - A descriptive name
   - A detailed description of who they are and what they need
   - Their likely referrer/traffic source (e.g., LinkedIn, Instagram, Google Search, Direct, etc.)
   - A complete design system with:
     * Primary color (hex code) that matches their preferences - analyze the current design and suggest variations
     * Font style (Serif, Sans-serif, Monospace, Rounded Sans, etc.) - observe the typography in the screenshot
     * Layout density (Compact, Spacious, or Masonry) - analyze the current layout
     * Border radius (0px, 8px, 20px, etc.) - observe the design elements
   - Copy tweaks (key messaging changes for their persona, e.g., hero_headline, CTA text, etc.)

Pay attention to:
- Color scheme and visual hierarchy
- Typography and font choices
- Layout structure and spacing
- Design style (modern, classic, playful, professional, etc.)
- Content and messaging
- Call-to-action placement and style

Make sure the 3 personas are meaningfully different from each other - they should represent distinct user segments with different needs, preferences, and likely sources of traffic.

Return the response as a valid JSON object matching this exact structure:
{{
  "business_model": "string",
  "target_audience_summary": "string",
  "buckets": [
    {{
      "name": "string",
      "description": "string",
      "likely_referrer": "string",
      "design_system": {{
        "primary_color": "string (hex code)",
        "font_style": "string",
        "layout_density": "string",
        "border_radius": "string"
      }},
      "copy_tweaks": {{
        "key": "value"
      }}
    }}
  ]
}}

Ensure you return exactly 3 buckets in the buckets array.
"""
            
            # Use Gemini Vision API
            response = self.model.generate_content(
                [image, prompt],
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=4000,
                    response_mime_type="application/json"
                )
            )
            
            # Parse the JSON response (same logic as text-based method)
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
            
            # Fix common JSON issues
            try:
                brace_count = 0
                last_valid_pos = len(response_text)
                for i, char in enumerate(response_text):
                    if char == '{':
                        brace_count += 1
                    elif char == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            last_valid_pos = i + 1
                
                if last_valid_pos < len(response_text):
                    response_text = response_text[:last_valid_pos]
            except Exception:
                pass
            
            # Parse JSON and validate with Pydantic
            try:
                data = json.loads(response_text)
            except json.JSONDecodeError as json_error:
                import re
                response_text = re.sub(r',(\s*[}\]])', r'\1', response_text)
                try:
                    data = json.loads(response_text)
                except json.JSONDecodeError:
                    raise Exception(f"Failed to parse JSON response from Gemini: {str(json_error)}\nResponse (first 1000 chars): {response_text[:1000]}")
            
            site_analysis = SiteAnalysis(**data)
            
            # Validate that we have exactly 3 buckets
            if len(site_analysis.buckets) != 3:
                raise ValueError(f"Expected 3 persona buckets, got {len(site_analysis.buckets)}")
            
            return site_analysis
            
        except Exception as e:
            raise Exception(f"Failed to generate personas from screenshot: {str(e)}")
    
    async def generate_personas_from_screenshot(self, screenshot_path: str, url: str) -> SiteAnalysis:
        """
        Generate 3 distinct persona buckets based on screenshot analysis (async wrapper).
        
        Args:
            screenshot_path: Path to the screenshot image
            url: Original URL of the website
            
        Returns:
            SiteAnalysis with business model and 3 persona buckets
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self._generate_personas_from_screenshot_sync,
            screenshot_path,
            url
        )

