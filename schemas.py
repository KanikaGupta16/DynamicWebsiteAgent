from typing import List, Optional
from pydantic import BaseModel


class DesignSystem(BaseModel):
    primary_color: str  # Hex code
    font_style: str  # e.g., "Serif", "Monospace", "Rounded Sans"
    layout_density: str  # "Compact", "Spacious", "Masonry"
    border_radius: str  # "0px", "8px", "20px"


class PersonaBucket(BaseModel):
    name: str  # e.g., "The Enterprise CTO"
    description: str
    likely_referrer: str  # e.g., "LinkedIn", "Instagram"
    design_system: DesignSystem
    copy_tweaks: dict[str, str]  # e.g., {"hero_headline": "Enterprise-Grade Security"}
    generated_html: Optional[str] = None  # Persona-specific HTML variation


class SiteAnalysis(BaseModel):
    business_model: str
    target_audience_summary: str
    buckets: List[PersonaBucket]
    screenshot_path: Optional[str] = None  # Path to screenshot if available

