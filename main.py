"""FastAPI application for Generative UI Intelligence Backend."""
import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import HttpUrl
from dotenv import load_dotenv

from schemas import SiteAnalysis
from services.scraper import ScraperService
from services.gemini_service import GeminiService
from services.website_generator import WebsiteGenerator
from services.screenshot_service import ScreenshotService
from services.github_service import GitHubService
from fastapi.responses import HTMLResponse

# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown."""
    # Startup
    yield
    # Shutdown (cleanup if needed)


app = FastAPI(
    title="Generative UI Intelligence Backend",
    description="API for analyzing websites and generating user persona buckets with design recommendations",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for serving screenshots
screenshots_dir = Path("screenshots")
screenshots_dir.mkdir(exist_ok=True)
app.mount("/screenshots", StaticFiles(directory="screenshots"), name="screenshots")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Generative UI Intelligence Backend",
        "version": "1.0.0",
        "endpoints": {
            "analyze": "/analyze?url=<website_url>",
            "analyze-screenshot": "/analyze-screenshot?url=<website_url>",
            "analyze-github": "/analyze-github?url=<github_url>",
            "preview": "/preview?url=<website_url>&persona=<0|1|2>"
        }
    }


@app.get("/analyze", response_model=SiteAnalysis)
async def analyze_website(url: HttpUrl):
    """
    Analyze a website and generate 3 distinct user persona buckets.
    
    Args:
        url: The URL of the website to analyze
        
    Returns:
        SiteAnalysis with business model, target audience, and 3 persona buckets
    """
    url_str = str(url)
    
    try:
        # Initialize services
        gemini_service = GeminiService()
        website_generator = WebsiteGenerator()
        
        # Scrape the website (both text and HTML)
        async with ScraperService() as scraper:
            scrape_result = await scraper.scrape_url_with_html(url_str)
            website_content = scrape_result['content']
            website_html = scrape_result['html']
        
        # If content is empty but HTML exists, extract text from HTML
        if (not website_content or len(website_content.strip()) < 50) and website_html:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(website_html, 'html.parser')
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            website_content = soup.get_text(separator=' ', strip=True)
        
        # If still no content, try a direct HTTP request as last resort
        if not website_content or len(website_content.strip()) < 50:
            try:
                import httpx
                async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                    response = await client.get(url_str, headers={
                        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
                    })
                    if response.status_code == 200:
                        from bs4 import BeautifulSoup
                        soup = BeautifulSoup(response.text, 'html.parser')
                        for script in soup(["script", "style", "nav", "footer", "header"]):
                            script.decompose()
                        website_content = soup.get_text(separator=' ', strip=True)
                        if not website_html:
                            website_html = response.text
            except Exception as e:
                print(f"Final fallback also failed: {str(e)}")
        
        if not website_content or len(website_content.strip()) < 50:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to extract meaningful content from the website. Content length: {len(website_content) if website_content else 0}. The URL may be invalid or the site may be blocking scrapers."
            )
        
        # Generate personas using Gemini
        site_analysis = await gemini_service.generate_personas(website_content, url_str)
        
        # Generate HTML variations for each persona
        if website_html:
            for bucket in site_analysis.buckets:
                try:
                    persona_html = website_generator.generate_persona_html(
                        website_html, 
                        bucket, 
                        url_str
                    )
                    bucket.generated_html = persona_html
                except Exception as e:
                    # If HTML generation fails, continue without it
                    print(f"Warning: Failed to generate HTML for persona {bucket.name}: {str(e)}")
        
        return site_analysis
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/preview", response_class=HTMLResponse)
async def preview_persona_website(url: HttpUrl, persona: int = 0):
    """
    Preview a persona-specific website variation.
    
    Args:
        url: The URL of the website to analyze
        persona: Persona index (0, 1, or 2)
        
    Returns:
        HTML content for the persona-specific website variation
    """
    if persona < 0 or persona > 2:
        raise HTTPException(status_code=400, detail="Persona index must be 0, 1, or 2")
    
    url_str = str(url)
    
    try:
        # Initialize services
        gemini_service = GeminiService()
        website_generator = WebsiteGenerator()
        
        # Use screenshot service to get HTML (works better for JS-heavy sites)
        website_html = None
        website_content = None
        
        # Try screenshot service first (gets rendered HTML)
        try:
            from playwright.async_api import async_playwright
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.goto(url_str, wait_until='networkidle', timeout=30000)
                await page.wait_for_timeout(2000)  # Wait for JS to execute
                website_html = await page.content()
                website_content = await page.inner_text('body')
                await browser.close()
        except Exception as e:
            print(f"Screenshot service failed, trying scraper: {str(e)}")
            # Fallback to scraper
            async with ScraperService() as scraper:
                scrape_result = await scraper.scrape_url_with_html(url_str)
                website_content = scrape_result['content']
                website_html = scrape_result['html']
        
        if not website_content or len(website_content.strip()) < 50:
            raise HTTPException(
                status_code=400,
                detail="Failed to extract meaningful content from the website."
            )
        
        if not website_html:
            raise HTTPException(
                status_code=400,
                detail="Failed to extract HTML content from the website."
            )
        
        # Generate personas using Gemini
        site_analysis = await gemini_service.generate_personas(website_content, url_str)
        
        # Get the requested persona
        if persona >= len(site_analysis.buckets):
            raise HTTPException(status_code=400, detail=f"Persona index {persona} not available")
        
        selected_persona = site_analysis.buckets[persona]
        
        # Generate HTML for the persona
        persona_html = website_generator.generate_persona_html(
            website_html,
            selected_persona,
            url_str
        )
        
        return HTMLResponse(content=persona_html)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/analyze-screenshot", response_model=SiteAnalysis)
async def analyze_website_screenshot(url: HttpUrl):
    """
    Analyze a website using screenshot and generate 3 distinct user persona buckets.
    This method works better for modern JavaScript-heavy websites.
    
    Args:
        url: The URL of the website to analyze
        
    Returns:
        SiteAnalysis with business model, target audience, screenshot path, and 3 persona buckets
    """
    url_str = str(url)
    
    try:
        # Initialize services
        gemini_service = GeminiService()
        
        # Take screenshot of the website
        async with ScreenshotService() as screenshot_service:
            screenshot_path = await screenshot_service.take_screenshot(url_str)
        
        if not screenshot_path:
            raise HTTPException(
                status_code=400,
                detail="Failed to capture screenshot of the website. The URL may be invalid or the site may be blocking access."
            )
        
        # Generate personas using Gemini Vision API
        site_analysis = await gemini_service.generate_personas_from_screenshot(screenshot_path, url_str)
        
        # Add screenshot path to response (relative URL for frontend)
        screenshot_filename = os.path.basename(screenshot_path)
        site_analysis.screenshot_path = f"/screenshots/{screenshot_filename}"
        
        return site_analysis
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/analyze-github", response_model=SiteAnalysis)
async def analyze_github_repository(url: HttpUrl):
    """
    Analyze a GitHub repository and generate 3 distinct user persona buckets.
    
    Args:
        url: The GitHub repository URL to analyze
        
    Returns:
        SiteAnalysis with business model, target audience, and 3 persona buckets
    """
    url_str = str(url)
    
    try:
        # Initialize services
        github_service = GitHubService()
        gemini_service = GeminiService()
        
        # Analyze GitHub repository (sync method, run in executor)
        import asyncio
        loop = asyncio.get_event_loop()
        repo_analysis = await loop.run_in_executor(
            None,
            github_service.analyze_repository,
            url_str
        )
        
        # Format analysis for persona generation
        analysis_text = github_service.format_analysis_for_persona_generation(repo_analysis)
        
        if not analysis_text or len(analysis_text.strip()) < 50:
            raise HTTPException(
                status_code=400,
                detail="Failed to extract meaningful information from the GitHub repository."
            )
        
        # Generate personas using Gemini
        site_analysis = await gemini_service.generate_personas(analysis_text, url_str)
        
        return site_analysis
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    from pathlib import Path
    uvicorn.run(app, host="0.0.0.0", port=8000)

