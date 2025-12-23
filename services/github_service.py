"""GitHub service for analyzing GitHub repositories."""
import os
import re
from typing import Optional, Dict, List
from github import Github
from urllib.parse import urlparse


class GitHubService:
    """Service for analyzing GitHub repositories."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize GitHub service.
        
        Args:
            api_key: GitHub API token. If None, will use GITHUB_TOKEN env var.
        """
        api_key = api_key or os.getenv("GITHUB_TOKEN")
        if not api_key:
            # GitHub API works without token for public repos, but rate limits are lower
            print("Warning: No GITHUB_TOKEN found. Using unauthenticated access (lower rate limits).")
            self.github = Github()
        else:
            self.github = Github(api_key)
    
    def parse_github_url(self, url: str) -> Optional[Dict[str, str]]:
        """
        Parse GitHub URL to extract owner and repo.
        
        Args:
            url: GitHub URL (e.g., https://github.com/owner/repo)
            
        Returns:
            Dictionary with 'owner' and 'repo' keys, or None if invalid
        """
        parsed = urlparse(url)
        
        # Handle different GitHub URL formats
        if 'github.com' not in parsed.netloc:
            return None
        
        path_parts = [p for p in parsed.path.split('/') if p]
        
        if len(path_parts) >= 2:
            return {
                'owner': path_parts[0],
                'repo': path_parts[1]
            }
        
        return None
    
    def analyze_repository(self, github_url: str) -> Dict[str, any]:
        """
        Analyze a GitHub repository to extract design system and project info.
        
        Args:
            github_url: GitHub repository URL
            
        Returns:
            Dictionary with repository analysis including:
            - description: Project description
            - tech_stack: List of technologies used
            - design_tokens: Extracted design system tokens
            - structure: Repository structure info
        """
        repo_info = self.parse_github_url(github_url)
        if not repo_info:
            raise ValueError(f"Invalid GitHub URL: {github_url}")
        
        try:
            repo = self.github.get_repo(f"{repo_info['owner']}/{repo_info['repo']}")
            
            analysis = {
                'description': repo.description or '',
                'tech_stack': [],
                'design_tokens': {
                    'colors': [],
                    'fonts': [],
                    'spacing': []
                },
                'structure': {
                    'has_tailwind': False,
                    'has_css': False,
                    'has_components': False
                },
                'readme_content': '',
                'package_json': {}
            }
            
            # Get README
            try:
                readme = repo.get_readme()
                analysis['readme_content'] = readme.decoded_content.decode('utf-8')[:5000]
            except Exception:
                pass
            
            # Get package.json if exists
            try:
                package_json = repo.get_contents("package.json")
                import json
                analysis['package_json'] = json.loads(package_json.decoded_content.decode('utf-8'))
                # Extract tech stack from dependencies
                deps = analysis['package_json'].get('dependencies', {})
                dev_deps = analysis['package_json'].get('devDependencies', {})
                all_deps = {**deps, **dev_deps}
                analysis['tech_stack'] = list(all_deps.keys())[:20]  # Top 20
            except Exception:
                pass
            
            # Check for design system files
            try:
                contents = repo.get_contents("")
                for item in contents:
                    if item.type == "file":
                        filename = item.name.lower()
                        if 'tailwind.config' in filename:
                            analysis['structure']['has_tailwind'] = True
                            # Try to extract colors from tailwind config
                            try:
                                config_content = item.decoded_content.decode('utf-8')
                                # Extract color definitions (basic regex)
                                colors = re.findall(r'#[0-9A-Fa-f]{6}', config_content)
                                analysis['design_tokens']['colors'].extend(colors[:10])
                            except Exception:
                                pass
                        elif filename.endswith('.css'):
                            analysis['structure']['has_css'] = True
                            # Try to extract CSS variables
                            try:
                                css_content = item.decoded_content.decode('utf-8')
                                # Extract CSS custom properties
                                css_vars = re.findall(r'--[\w-]+:\s*([^;]+)', css_content)
                                analysis['design_tokens']['colors'].extend(
                                    [v.strip() for v in css_vars if '#' in v or 'rgb' in v][:10]
                                )
                            except Exception:
                                pass
            except Exception:
                pass
            
            # Check for component directories
            try:
                contents = repo.get_contents("")
                for item in contents:
                    if item.type == "dir":
                        dirname = item.name.lower()
                        if any(x in dirname for x in ['component', 'ui', 'design', 'style']):
                            analysis['structure']['has_components'] = True
                            break
            except Exception:
                pass
            
            return analysis
            
        except Exception as e:
            raise Exception(f"Failed to analyze GitHub repository: {str(e)}")
    
    def format_analysis_for_persona_generation(self, analysis: Dict) -> str:
        """
        Format GitHub analysis into text for persona generation.
        
        Args:
            analysis: Repository analysis dictionary
            
        Returns:
            Formatted text string for AI analysis
        """
        text_parts = []
        
        if analysis.get('description'):
            text_parts.append(f"Project Description: {analysis['description']}")
        
        if analysis.get('readme_content'):
            text_parts.append(f"\nREADME Content:\n{analysis['readme_content']}")
        
        if analysis.get('tech_stack'):
            text_parts.append(f"\nTechnology Stack: {', '.join(analysis['tech_stack'])}")
        
        if analysis.get('package_json'):
            pkg = analysis['package_json']
            if pkg.get('name'):
                text_parts.append(f"Project Name: {pkg['name']}")
            if pkg.get('description'):
                text_parts.append(f"Package Description: {pkg['description']}")
        
        if analysis.get('design_tokens', {}).get('colors'):
            text_parts.append(f"\nDesign Colors Found: {', '.join(analysis['design_tokens']['colors'][:5])}")
        
        if analysis.get('structure', {}).get('has_tailwind'):
            text_parts.append("\nUses Tailwind CSS for styling")
        
        return "\n".join(text_parts)

