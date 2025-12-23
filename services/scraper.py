"""Website scraping service using Crawl4AI."""
import asyncio
from typing import Optional
from crawl4ai import AsyncWebCrawler


class ScraperService:
    """Service for scraping and extracting content from websites."""
    
    def __init__(self):
        self.crawler: Optional[AsyncWebCrawler] = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.crawler = AsyncWebCrawler(verbose=False)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        # AsyncWebCrawler handles cleanup automatically
        self.crawler = None
    
    async def scrape_url_with_html(self, url: str) -> dict:
        """
        Scrape a URL and return both text content and HTML.
        
        Args:
            url: The URL to scrape
            
        Returns:
            Dictionary with 'content' (text) and 'html' keys
        """
        if not self.crawler:
            self.crawler = AsyncWebCrawler(verbose=False)
        
        try:
            try:
                from crawl4ai import CacheMode
                result = await self.crawler.arun(
                    url=url,
                    word_count_threshold=10,
                    cache_mode=CacheMode.BYPASS
                )
            except (ImportError, AttributeError, TypeError):
                result = await self.crawler.arun(
                    url=url,
                    word_count_threshold=10,
                    bypass_cache=True
                )
            
            # Debug: Check what attributes are available
            if result is None:
                raise Exception("Scraping returned None result")
            
            # Extract HTML first - check all possible attributes
            html = None
            # Try html (only if it has actual content)
            if hasattr(result, 'html') and result.html and len(result.html) > 100:
                html = result.html
            # Try cleaned_html
            if not html and hasattr(result, 'cleaned_html') and result.cleaned_html:
                html = result.cleaned_html
            # Try fit_html
            if not html and hasattr(result, 'fit_html') and result.fit_html:
                html = result.fit_html
            # Convert markdown to HTML as fallback
            if not html and hasattr(result, 'markdown') and result.markdown:
                try:
                    import markdown as md
                    html = f"<html><body>{md.markdown(result.markdown)}</body></html>"
                except ImportError:
                    html = f"<html><body><pre>{result.markdown}</pre></body></html>"
            
            # Extract text content - try multiple methods in order of preference
            content = ""
            
            # Method 1: Try extracted_content (often the best)
            if hasattr(result, 'extracted_content') and result.extracted_content:
                if isinstance(result.extracted_content, str):
                    content = result.extracted_content
                elif hasattr(result.extracted_content, 'text'):
                    content = result.extracted_content.text
            
            # Method 2: Try markdown
            if (not content or len(content.strip()) < 10) and hasattr(result, 'markdown') and result.markdown:
                content = result.markdown
            
            # Method 3: Try markdown_v2
            if (not content or len(content.strip()) < 10) and hasattr(result, 'markdown_v2') and result.markdown_v2:
                content = result.markdown_v2
            
            # Method 4: Try cleaned_html
            if (not content or len(content.strip()) < 10) and hasattr(result, 'cleaned_html') and result.cleaned_html:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(result.cleaned_html, 'html.parser')
                for script in soup(["script", "style", "nav", "footer", "header"]):
                    script.decompose()
                content = soup.get_text(separator=' ', strip=True)
            
            # Method 5: Try raw HTML (only if it has content)
            if (not content or len(content.strip()) < 10) and hasattr(result, 'html') and result.html and len(result.html) > 100:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(result.html, 'html.parser')
                for script in soup(["script", "style", "nav", "footer", "header"]):
                    script.decompose()
                content = soup.get_text(separator=' ', strip=True)
            
            # Method 6: Try fit_markdown or fit_html
            if (not content or len(content.strip()) < 10) and hasattr(result, 'fit_markdown') and result.fit_markdown:
                content = result.fit_markdown
            if (not content or len(content.strip()) < 10) and hasattr(result, 'fit_html') and result.fit_html:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(result.fit_html, 'html.parser')
                for script in soup(["script", "style"]):
                    script.decompose()
                content = soup.get_text(separator=' ', strip=True)
            
            return {
                'content': content.strip() if content else "",
                'html': html
            }
        except Exception as e:
            import traceback
            error_msg = f"Scraping failed: {str(e)}\n{traceback.format_exc()}"
            print(f"Warning: Crawl4AI failed: {str(e)}")
            # Fallback to HTTP request
            try:
                print("Trying HTTP fallback...")
                import httpx
                async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                    response = await client.get(url, headers={
                        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
                    })
                    if response.status_code == 200:
                        html_content = response.text
                        from bs4 import BeautifulSoup
                        soup = BeautifulSoup(html_content, 'html.parser')
                        for script in soup(["script", "style", "nav", "footer", "header"]):
                            script.decompose()
                        text_content = soup.get_text(separator=' ', strip=True)
                        print(f"✓ HTTP fallback successful: {len(text_content)} chars extracted")
                        return {
                            'content': text_content,
                            'html': html_content
                        }
                    else:
                        raise Exception(f"HTTP request failed with status {response.status_code}")
            except Exception as fallback_error:
                print(f"HTTP fallback also failed: {str(fallback_error)}")
                return {'content': "", 'html': None}
    
    async def scrape_url_html(self, url: str) -> Optional[str]:
        """
        Scrape a URL and return raw HTML content.
        
        Args:
            url: The URL to scrape
            
        Returns:
            Raw HTML content from the website, or None if unavailable
        """
        if not self.crawler:
            self.crawler = AsyncWebCrawler(verbose=False)
        
        try:
            try:
                from crawl4ai import CacheMode
                result = await self.crawler.arun(
                    url=url,
                    word_count_threshold=10,
                    cache_mode=CacheMode.BYPASS
                )
            except (ImportError, AttributeError, TypeError):
                result = await self.crawler.arun(
                    url=url,
                    word_count_threshold=10,
                    bypass_cache=True
                )
            
            # Return HTML in order of preference
            if hasattr(result, 'html') and result.html:
                return result.html
            elif hasattr(result, 'cleaned_html') and result.cleaned_html:
                return result.cleaned_html
            elif hasattr(result, 'markdown') and result.markdown:
                # Convert markdown back to basic HTML if needed
                from markdown import markdown
                return f"<html><body>{markdown(result.markdown)}</body></html>"
            else:
                return None
        except Exception as e:
            print(f"Warning: HTML scraping failed: {str(e)}")
            return None
    
    async def scrape_url(self, url: str) -> str:
        """
        Scrape a URL and extract markdown/text content.
        
        Args:
            url: The URL to scrape
            
        Returns:
            Extracted markdown/text content from the website
        """
        if not self.crawler:
            self.crawler = AsyncWebCrawler(verbose=False)
        
        try:
            # Scrape the website (without LLM extraction for simplicity)
            try:
                from crawl4ai import CacheMode
                result = await self.crawler.arun(
                    url=url,
                    word_count_threshold=10,
                    cache_mode=CacheMode.BYPASS
                )
            except (ImportError, AttributeError, TypeError):
                result = await self.crawler.arun(
                    url=url,
                    word_count_threshold=10,
                    bypass_cache=True
                )
            
            # Return markdown if available, otherwise fallback to text
            # Check available attributes and extract content
            if hasattr(result, 'markdown') and result.markdown:
                return result.markdown
            elif hasattr(result, 'cleaned_html') and result.cleaned_html:
                return result.cleaned_html
            elif hasattr(result, 'html') and result.html:
                # Extract text from HTML
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(result.html, 'html.parser')
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                text = soup.get_text(separator=' ', strip=True)
                return text
            elif hasattr(result, 'text') and result.text:
                return result.text
            else:
                # Try to get any text content from the result
                return str(result) if result else ""
                
        except Exception as e:
            # Fallback to basic text extraction if LLM extraction fails
            try:
                result = await self.crawler.arun(
                    url=url,
                    word_count_threshold=10,
                    bypass_cache=True
                )
                if hasattr(result, 'markdown') and result.markdown:
                    return result.markdown
                elif hasattr(result, 'cleaned_html') and result.cleaned_html:
                    return result.cleaned_html
                elif hasattr(result, 'html') and result.html:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(result.html, 'html.parser')
                    for script in soup(["script", "style"]):
                        script.decompose()
                    return soup.get_text(separator=' ', strip=True)
                elif hasattr(result, 'text') and result.text:
                    return result.text
                else:
                    return ""
            except Exception as fallback_error:
                raise Exception(f"Failed to scrape URL: {str(fallback_error)}")

