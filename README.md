# GEO Ad Platform

**Generative Engine Optimization platform for Small & Medium Businesses**

Optimize your digital presence so AI-powered search engines — ChatGPT, Google AI Overview, Perplexity, Microsoft Copilot — accurately reference and recommend your business.

## Features

| Feature | Description |
|---------|-------------|
| **AI Visibility Audit** | Analyze how AI engines currently see your website — content structure, schema markup, authority signals |
| **Content Optimizer** | Generate and optimize content designed to be cited by AI engines |
| **Citation Tracker** | Monitor when and where AI engines mention your business |
| **Competitor Analysis** | Compare your GEO performance against competitors |
| **Structured Data Generator** | Generate JSON-LD schema markup (LocalBusiness, Product, FAQ, Article, etc.) |
| **Brand Authority Score** | Measure E-E-A-T signals adapted for generative engines |

## Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy (async), SQLite
- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS, Recharts
- **AI Integration:** OpenAI API (optional, for content generation)

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env with your settings (OpenAI key is optional)

# Run the server
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000` with docs at `http://localhost:8000/docs`.

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The UI will be available at `http://localhost:5173`.

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/businesses/` | GET, POST | List/create businesses |
| `/api/audit/run` | POST | Run GEO audit |
| `/api/content/optimize` | POST | Optimize existing content |
| `/api/content/generate` | POST | Generate new GEO content |
| `/api/citations/track` | POST | Track AI citations |
| `/api/competitors/analyze` | POST | Analyze competitors |
| `/api/structured-data/generate` | POST | Generate schema markup |
| `/api/brand-authority/score` | POST | Calculate brand authority |

## What is GEO?

Generative Engine Optimization (GEO) is the practice of optimizing content and digital presence so that AI-powered search engines surface and recommend your business. Unlike traditional SEO which focuses on ranking in blue links, GEO focuses on:

- **Quotable Content** — Clear, definitive statements AI can cite directly
- **Structured Data** — JSON-LD schema that AI crawlers can parse
- **Authority Signals** — E-E-A-T (Experience, Expertise, Authoritativeness, Trustworthiness) adapted for AI
- **Citation Optimization** — Making your content the preferred source for AI responses

## Architecture

```
geo-ad-platform/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── config.py            # Settings & environment
│   │   ├── database.py          # Async SQLAlchemy setup
│   │   ├── models/              # SQLAlchemy models
│   │   │   ├── business.py
│   │   │   ├── audit.py
│   │   │   ├── content.py
│   │   │   ├── citation.py
│   │   │   └── competitor.py
│   │   ├── api/routes/          # API endpoints
│   │   │   ├── business.py
│   │   │   ├── audit.py
│   │   │   ├── content.py
│   │   │   ├── citations.py
│   │   │   ├── competitors.py
│   │   │   ├── structured_data.py
│   │   │   └── brand_authority.py
│   │   └── services/            # Business logic
│   │       ├── geo_audit.py
│   │       ├── content_optimizer.py
│   │       ├── citation_tracker.py
│   │       ├── competitor_analyzer.py
│   │       ├── structured_data.py
│   │       └── brand_authority.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── api/client.ts
│   │   ├── components/
│   │   │   ├── Layout.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   ├── ScoreGauge.tsx
│   │   │   ├── FindingsList.tsx
│   │   │   └── LoadingSpinner.tsx
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── AuditPage.tsx
│   │   │   ├── ContentPage.tsx
│   │   │   ├── CitationsPage.tsx
│   │   │   ├── CompetitorsPage.tsx
│   │   │   ├── StructuredDataPage.tsx
│   │   │   ├── BrandAuthorityPage.tsx
│   │   │   └── BusinessSetup.tsx
│   │   └── types/index.ts
│   └── package.json
└── README.md
```

## License

MIT
