#!/usr/bin/env python3
"""Script to save and open generated HTML files from the API."""
import sys
import json
import os
import subprocess
from urllib.parse import urlparse
import requests

def save_and_open_html(url: str, output_dir: str = "generated_html"):
    """
    Analyze a website, save generated HTML files, and open them.
    
    Args:
        url: Website URL to analyze
        output_dir: Directory to save HTML files
    """
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Call the API
    print(f"Analyzing {url}...")
    response = requests.get(f"http://localhost:8000/analyze", params={"url": url})
    
    if response.status_code != 200:
        print(f"Error: {response.status_code}")
        print(response.text)
        return
    
    data = response.json()
    domain = urlparse(url).netloc.replace('.', '_')
    
    # Save each persona HTML
    saved_files = []
    for i, bucket in enumerate(data.get('buckets', [])):
        if bucket.get('generated_html'):
            # Clean filename
            persona_name = bucket['name'].replace(' ', '_').replace('/', '_').replace('\\', '_')
            persona_name = ''.join(c for c in persona_name if c.isalnum() or c in ('_', '-'))
            filename = f"{output_dir}/{domain}_persona_{i}_{persona_name}.html"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(bucket['generated_html'])
            
            saved_files.append(filename)
            print(f"✓ Saved: {filename}")
    
    # Open files in browser
    print(f"\nOpening {len(saved_files)} HTML files in browser...")
    for filename in saved_files:
        try:
            subprocess.run(['open', filename], check=True)
            print(f"  Opened: {filename}")
        except Exception as e:
            print(f"  Failed to open {filename}: {e}")
    
    print(f"\n✓ Generated {len(saved_files)} persona-specific HTML files")
    return saved_files

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 save_and_open_html.py <url>")
        print("Example: python3 save_and_open_html.py https://example.com")
        sys.exit(1)
    
    url = sys.argv[1]
    save_and_open_html(url)

