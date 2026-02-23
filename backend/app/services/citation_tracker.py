"""
Citation Tracker Service
Monitors and simulates how AI engines cite a business across various queries.
Provides citation rate analysis and trend tracking.
"""

import re
import json
import httpx
from typing import Optional
from datetime import datetime


class CitationTrackerService:
    """Tracks business citations across AI search engines."""

    DEFAULT_ENGINES = ["chatgpt", "perplexity", "google_ai", "copilot"]

    async def track(
        self,
        business,
        queries: list[str],
        engines: Optional[list[str]] = None,
    ) -> dict:
        """Track citations for a business across AI engines for given queries."""
        engines = engines or self.DEFAULT_ENGINES
        citations = []
        total_cited = 0
        engine_stats = {}

        for engine in engines:
            engine_stats[engine] = {"checked": 0, "cited": 0}
            for query in queries:
                result = await self._check_citation(business, query, engine)
                citations.append(result)
                engine_stats[engine]["checked"] += 1
                if result["cited"]:
                    total_cited += 1
                    engine_stats[engine]["cited"] += 1

        total_checks = len(queries) * len(engines)
        citation_rate = (total_cited / total_checks * 100) if total_checks > 0 else 0

        summary = {
            "total_queries": len(queries),
            "engines_checked": engines,
            "total_checks": total_checks,
            "total_citations": total_cited,
            "citation_rate": round(citation_rate, 1),
            "engine_breakdown": {
                engine: {
                    "citation_rate": round(
                        (stats["cited"] / stats["checked"] * 100) if stats["checked"] > 0 else 0, 1
                    ),
                    "cited": stats["cited"],
                    "checked": stats["checked"],
                }
                for engine, stats in engine_stats.items()
            },
            "period": datetime.utcnow().strftime("%Y-%m"),
        }

        return {"citations": citations, "summary": summary}

    async def _check_citation(self, business, query: str, engine: str) -> dict:
        """
        Simulate checking if a business is cited by an AI engine for a given query.

        In production, this would interface with actual AI engine APIs or
        use web scraping to check real citations. For the MVP, we use
        heuristic analysis based on the business's web presence.
        """
        result = {
            "engine": engine,
            "query": query,
            "cited": 0,
            "position": None,
            "snippet": None,
            "url_cited": None,
        }

        # Simulate citation checking via web presence analysis
        try:
            citation_likelihood = await self._estimate_citation_likelihood(business, query)

            if citation_likelihood > 0.6:
                result["cited"] = 1
                result["position"] = 1 if citation_likelihood > 0.8 else 2
                result["snippet"] = f"Based on analysis, {business.name} appears relevant for '{query}'"
                result["url_cited"] = business.url
            elif citation_likelihood > 0.4:
                result["cited"] = 1
                result["position"] = 3
                result["snippet"] = f"{business.name} may be referenced in responses about '{query}'"
                result["url_cited"] = business.url

        except Exception:
            pass

        return result

    async def _estimate_citation_likelihood(self, business, query: str) -> float:
        """
        Estimate the likelihood an AI engine would cite this business for a query.
        Uses multiple signals to produce a probability score.
        """
        score = 0.0

        # Business name relevance to query
        query_lower = query.lower()
        name_lower = business.name.lower()
        if name_lower in query_lower:
            score += 0.3

        # Keyword overlap
        if business.target_keywords:
            try:
                keywords = json.loads(business.target_keywords) if isinstance(business.target_keywords, str) else business.target_keywords
                for kw in keywords:
                    if kw.lower() in query_lower:
                        score += 0.15
            except (json.JSONDecodeError, TypeError):
                pass

        # Industry relevance
        if business.industry and business.industry.lower() in query_lower:
            score += 0.2

        # Check actual web presence for the query
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Check if site has content matching the query
                search_url = f"{business.url}"
                resp = await client.get(search_url, follow_redirects=True,
                                       headers={"User-Agent": "GEOCitationBot/1.0"})
                if resp.status_code == 200:
                    page_text = resp.text.lower()
                    query_terms = query_lower.split()
                    matches = sum(1 for term in query_terms if term in page_text)
                    term_coverage = matches / len(query_terms) if query_terms else 0
                    score += term_coverage * 0.3
        except Exception:
            pass

        # Existing GEO score factor
        if business.geo_score:
            score += (business.geo_score / 100) * 0.1

        return min(score, 1.0)

    async def get_trending_queries(self, business) -> list[str]:
        """Suggest queries that the business should track based on industry and keywords."""
        suggestions = []

        if business.industry:
            industry = business.industry.lower()
            suggestions.extend([
                f"best {industry} services",
                f"top {industry} companies",
                f"{industry} near me",
                f"how to choose a {industry}",
                f"what is the best {industry}",
                f"{industry} reviews",
                f"affordable {industry}",
            ])

        if business.target_keywords:
            try:
                keywords = json.loads(business.target_keywords) if isinstance(business.target_keywords, str) else business.target_keywords
                for kw in keywords:
                    suggestions.extend([
                        f"best {kw}",
                        f"how to {kw}",
                        f"{kw} guide",
                    ])
            except (json.JSONDecodeError, TypeError):
                pass

        return suggestions[:20]
