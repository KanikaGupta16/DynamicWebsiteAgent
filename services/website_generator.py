"""Website generator service for creating persona-specific HTML variations."""
import re
from typing import Optional
from bs4 import BeautifulSoup, Tag
from schemas import PersonaBucket


class WebsiteGenerator:
    """Service for generating persona-specific website variations."""
    
    def __init__(self):
        """Initialize the website generator."""
        pass
    
    def _get_font_family(self, font_style: str) -> str:
        """Convert font style to CSS font-family."""
        font_map = {
            "Serif": "Georgia, 'Times New Roman', serif",
            "Sans-serif": "'Helvetica Neue', Arial, sans-serif",
            "Monospace": "'Courier New', monospace",
            "Rounded Sans": "'SF Rounded', 'Helvetica Rounded', Arial Rounded, sans-serif",
        }
        return font_map.get(font_style, "Arial, sans-serif")
    
    def _generate_css(self, persona: PersonaBucket) -> str:
        """Generate CSS based on persona design system."""
        design = persona.design_system
        font_family = self._get_font_family(design.font_style)
        
        # Calculate spacing based on layout density
        spacing_map = {
            "Compact": "0.5rem",
            "Spacious": "2rem",
            "Masonry": "1rem"
        }
        spacing = spacing_map.get(design.layout_density, "1rem")
        
        css = f"""
        <style>
        /* Persona: {persona.name} */
        :root {{
            --persona-primary: {design.primary_color};
            --persona-border-radius: {design.border_radius};
            --persona-spacing: {spacing};
        }}
        
        * {{
            font-family: {font_family} !important;
        }}
        
        body {{
            font-family: {font_family} !important;
        }}
        
        /* Primary color applications */
        a, .link, [class*="button"], [class*="btn"], button,
        [class*="cta"], [class*="primary"], [class*="accent"] {{
            color: {design.primary_color} !important;
            border-color: {design.primary_color} !important;
        }}
        
        [class*="button"]:hover, [class*="btn"]:hover, button:hover,
        [class*="cta"]:hover, [class*="primary"]:hover {{
            background-color: {design.primary_color} !important;
            color: white !important;
        }}
        
        /* Border radius */
        img, [class*="card"], [class*="box"], [class*="container"],
        button, [class*="button"], [class*="btn"] {{
            border-radius: {design.border_radius} !important;
        }}
        
        /* Layout density */
        .container, [class*="container"], main, section {{
            padding: {spacing} !important;
        }}
        
        [class*="grid"], [class*="flex"] {{
            gap: {spacing} !important;
        }}
        
        /* Hero section styling */
        [class*="hero"], [class*="banner"], header {{
            background: linear-gradient(135deg, {design.primary_color}15 0%, {design.primary_color}05 100%) !important;
        }}
        
        /* Headings */
        h1, h2, h3, [class*="headline"], [class*="title"] {{
            color: {design.primary_color} !important;
            font-weight: bold !important;
        }}
        </style>
        """
        return css
    
    def _apply_copy_tweaks(self, soup: BeautifulSoup, persona: PersonaBucket) -> BeautifulSoup:
        """Apply copy tweaks to HTML content."""
        copy_tweaks = persona.copy_tweaks
        
        # Find and replace hero headlines
        if "hero_headline" in copy_tweaks:
            # Try to find h1 in hero sections
            hero_h1 = soup.find('h1')
            if hero_h1:
                hero_h1.string = copy_tweaks["hero_headline"]
            else:
                # Try to find any h1
                h1 = soup.find('h1')
                if h1:
                    h1.string = copy_tweaks["hero_headline"]
        
        # Apply CTA text changes
        cta_keys = [k for k in copy_tweaks.keys() if 'cta' in k.lower() or 'button' in k.lower()]
        for cta_key in cta_keys:
            new_text = copy_tweaks[cta_key]
            # Find buttons and CTAs
            buttons = soup.find_all(['button', 'a'], class_=re.compile(r'cta|button|btn', re.I))
            if buttons:
                for btn in buttons[:2]:  # Update first 2 buttons
                    if btn.string:
                        btn.string = new_text
                    elif btn.get_text():
                        btn.clear()
                        btn.append(new_text)
        
        # Apply other copy tweaks to common elements
        for key, value in copy_tweaks.items():
            if key not in ['hero_headline'] and 'cta' not in key.lower():
                # Try to find elements with matching class or id
                elements = soup.find_all(class_=re.compile(key, re.I))
                if not elements:
                    elements = soup.find_all(id=re.compile(key, re.I))
                if elements:
                    for elem in elements[:1]:  # Update first matching element
                        if elem.string:
                            elem.string = value
                        elif elem.get_text():
                            elem.clear()
                            elem.append(value)
        
        return soup
    
    def generate_persona_html(self, original_html: str, persona: PersonaBucket, url: str) -> str:
        """
        Generate persona-specific HTML variation.
        
        Args:
            original_html: Original HTML content
            persona: Persona bucket with design system and copy tweaks
            url: Original URL for reference
            
        Returns:
            Modified HTML with persona-specific styling and content
        """
        try:
            # Parse HTML
            soup = BeautifulSoup(original_html, 'html.parser')
            
            # Apply copy tweaks first (before CSS injection)
            soup = self._apply_copy_tweaks(soup, persona)
            
            # Generate CSS
            css = self._generate_css(persona)
            
            # Inject CSS into head
            if soup.head:
                # Remove existing persona styles if any
                for style_tag in soup.head.find_all('style', string=re.compile('Persona:')):
                    style_tag.decompose()
                # Add new style
                style_tag = soup.new_tag('style')
                style_tag.string = css
                soup.head.append(style_tag)
            else:
                # Create head if it doesn't exist
                head = soup.new_tag('head')
                style_tag = soup.new_tag('style')
                style_tag.string = css
                head.append(style_tag)
                if soup.html:
                    soup.html.insert(0, head)
                else:
                    soup.insert(0, head)
            
            # Add a comment indicating this is a persona variation
            persona_comment = soup.new_string(f"\n<!-- Persona Variation: {persona.name} -->\n")
            if soup.html:
                soup.html.insert(0, persona_comment)
            
            return str(soup)
            
        except Exception as e:
            # If HTML generation fails, return a simple HTML page with persona info
            return f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>{persona.name} - Website Variation</title>
                {self._generate_css(persona)}
            </head>
            <body>
                <div style="padding: 2rem; max-width: 800px; margin: 0 auto;">
                    <h1>{persona.name}</h1>
                    <p><strong>Description:</strong> {persona.description}</p>
                    <p><strong>Likely Referrer:</strong> {persona.likely_referrer}</p>
                    <h2>Design System</h2>
                    <ul>
                        <li>Primary Color: {persona.design_system.primary_color}</li>
                        <li>Font Style: {persona.design_system.font_style}</li>
                        <li>Layout Density: {persona.design_system.layout_density}</li>
                        <li>Border Radius: {persona.design_system.border_radius}</li>
                    </ul>
                    <h2>Copy Tweaks</h2>
                    <ul>
                        {''.join([f'<li><strong>{k}:</strong> {v}</li>' for k, v in persona.copy_tweaks.items()])}
                    </ul>
                    <p><em>Note: Original HTML parsing failed. This is a fallback view.</em></p>
                    <p><a href="{url}">View Original Website</a></p>
                </div>
            </body>
            </html>
            """
