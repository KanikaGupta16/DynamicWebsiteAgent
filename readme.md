# Generative UI Intelligence Backend

An API backend and frontend that analyzes websites and automatically generates 3 distinct user persona buckets with specific UI/UX design recommendations.

## Features

- **Website Scraping**: Uses Crawl4AI to extract content from any website
- **Screenshot Analysis**: Uses Playwright to capture full-page screenshots for JavaScript-heavy SPAs
- **GitHub Analysis**: Analyzes GitHub repositories to extract design systems and tech stacks
- **AI-Powered Analysis**: Leverages Google Gemini 2.5 Flash (with Vision API) to analyze websites and generate personas
- **Structured Outputs**: Uses Pydantic schemas with JSON mode for type-safe AI responses
- **Frontend UI**: Next.js frontend with Tailwind CSS for visualizing persona outputs
- **FastAPI**: Async, high-performance API framework

## Tech Stack

### Backend
- **FastAPI**: Async web framework
- **Crawl4AI**: Website scraping and content extraction
- **Playwright**: Screenshot capture for modern websites
- **Google Gemini 2.5 Flash**: AI analysis and persona generation (with Vision API support)
- **Pydantic**: Data validation and structured outputs
- **PyGithub**: GitHub repository analysis
- **BeautifulSoup4**: HTML parsing and manipulation

### Frontend
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first CSS framework
- **React**: UI library

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Playwright (for Crawl4AI and Screenshots)

```bash
playwright install
```

### 3. Configure Environment Variables

Create a `.env` file in the root directory:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
# Optional: For GitHub analysis (increases rate limits)
GITHUB_TOKEN=your_github_token_here
```

### 4. Run the Backend Server

```bash
python3 main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### 5. Run the Frontend

In a separate terminal:

```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

### GET `/`

Root endpoint with API information.

### GET `/analyze?url=<website_url>`

Analyzes a website using HTML scraping and returns 3 distinct user persona buckets with design recommendations.

**Example Request:**
```bash
curl "http://localhost:8000/analyze?url=https://example.com"
```

### GET `/analyze-screenshot?url=<website_url>`

Analyzes a website using screenshot capture (better for JavaScript-heavy SPAs) and returns 3 distinct user persona buckets with design recommendations.

**Example Request:**
```bash
curl "http://localhost:8000/analyze-screenshot?url=https://example.com"
```

### GET `/analyze-github?url=<github_url>`

Analyzes a GitHub repository and returns 3 distinct user persona buckets with design recommendations based on the codebase.

**Example Request:**
```bash
curl "http://localhost:8000/analyze-github?url=https://github.com/owner/repo"
```

### GET `/preview?url=<website_url>&persona=<0|1|2>`

Returns HTML preview of a persona-specific website variation.

**Example Request:**
```bash
curl "http://localhost:8000/preview?url=https://example.com&persona=0"
```

**Response:**
```json
{
  "business_model": "SaaS",
  "target_audience_summary": "Small to medium businesses looking for productivity tools",
  "buckets": [
    {
      "name": "The Enterprise CTO",
      "description": "Technical decision maker focused on security and scalability",
      "likely_referrer": "LinkedIn",
      "design_system": {
        "primary_color": "#1E40AF",
        "font_style": "Sans-serif",
        "layout_density": "Compact",
        "border_radius": "8px"
      },
      "copy_tweaks": {
        "hero_headline": "Enterprise-Grade Security",
        "cta_text": "Schedule Enterprise Demo"
      }
    },
    ...
  ]
}
```

## Project Structure

```
.
├── main.py                      # FastAPI application
├── schemas.py                   # Pydantic data models
├── requirements.txt             # Python dependencies
├── package.json                 # Node.js dependencies
├── tsconfig.json                # TypeScript configuration
├── tailwind.config.js           # Tailwind CSS configuration
├── .env.example                 # Environment variables template
├── app/                         # Next.js app directory
│   ├── layout.tsx              # Root layout
│   ├── page.tsx                 # Main page with URL input
│   └── globals.css              # Global styles
├── components/                  # React components
│   ├── PersonaCard.tsx          # Individual persona display
│   ├── PersonaGrid.tsx          # Grid of all personas
│   └── DesignSystemPreview.tsx  # Visual design system preview
├── services/                    # Backend services
│   ├── __init__.py
│   ├── scraper.py               # Website scraping service
│   ├── screenshot_service.py    # Screenshot capture service
│   ├── github_service.py        # GitHub repository analysis
│   ├── gemini_service.py        # Gemini AI integration (text + vision)
│   └── website_generator.py     # HTML/CSS generation for personas
└── screenshots/                 # Screenshot storage directory
```

## Development

### API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## License

MIT

