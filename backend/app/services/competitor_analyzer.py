"""
Competitor Analyzer Service
Compares a business's GEO performance against competitors.
Analyzes competitor websites for GEO signals and provides actionable insights.
"""

import httpx
from bs4 import BeautifulSoup
import json
import re
from typing import Optional
from urllib.parse import urlparse


class CompetitorAnalyzerService:
    """Analyzes and compares GEO performance against competitors."""

    async def analyze(self, business, competitor_urls: list[str]) -> dict:
        """Analyze competitors and compare their GEO performance."""
        business_signals = await self._analyze_site(business.url, business.name)
        business_score = self._calculate_geo_score(business_signals)

        competitors = []
        for url in competitor_urls:
            name = urlparse(url).netloc.replace("www.", "").split(".")[0].title()
            comp_signals = await self._analyze_site(url, name)
            comp_score = self._calculate_geo_score(comp_signals)

            strengths = self._identify_strengths(comp_signals, business_signals)
            weaknesses = self._identify_weaknesses(comp_signals, business_signals)

            competitors.append({
                "name": name,
                "url": url,
                "geo_score": round(comp_score, 1),
                "citation_rate": round(comp_signals.get("estimated_citation_rate", 0), 1),
                "strengths": strengths,
                "weaknesses": weaknesses,
                "comparison_data": {
                    "content_depth": comp_signals.get("word_count", 0),
                    "schema_types": comp_signals.get("schema_types", []),
                    "has_faq": comp_signals.get("has_faq", False),
                    "external_links": comp_signals.get("external_links", 0),
                    "heading_structure": comp_signals.get("heading_count", 0),
                },
            })

        insights = self._generate_insights(business_signals, business_score, competitors)

        return {
            "business_score": round(business_score, 1),
            "competitors": competitors,
            "insights": insights,
        }

    async def _analyze_site(self, url: str, name: str) -> dict:
        """Analyze a website for GEO-relevant signals."""
        signals = {
            "name": name,
            "url": url,
            "word_count": 0,
            "heading_count": 0,
            "has_faq": False,
            "has_schema": False,
            "schema_types": [],
            "external_links": 0,
            "internal_links": 0,
            "has_statistics": False,
            "has_lists": False,
            "has_author_info": False,
            "has_about_page": False,
            "has_reviews": False,
            "meta_description_length": 0,
            "images_with_alt": 0,
            "estimated_citation_rate": 0,
            "fetch_success": False,
        }

        try:
            async with httpx.AsyncClient(
                follow_redirects=True, timeout=15.0,
                headers={"User-Agent": "GEOAnalyzerBot/1.0"}
            ) as client:
                response = await client.get(url)
                if response.status_code == 200:
                    signals["fetch_success"] = True
                    soup = BeautifulSoup(response.text, "html.parser")
                    signals = self._extract_signals(soup, signals, url)
        except Exception:
            pass

        return signals

    def _extract_signals(self, soup: BeautifulSoup, signals: dict, base_url: str) -> dict:
        body = soup.find("body")
        if body:
            text = body.get_text(separator=" ", strip=True)
            signals["word_count"] = len(text.split())
            signals["has_statistics"] = bool(re.search(r'\d+%|\$[\d,.]+|\d+\.\d+', text))
            signals["has_lists"] = bool(soup.find_all(["ul", "ol"]))

            text_lower = text.lower()
            signals["has_faq"] = any(
                ind in text_lower
                for ind in ["faq", "frequently asked", "common questions"]
            )
            signals["has_author_info"] = any(
                ind in text_lower
                for ind in ["author", "written by", "expert", "by "]
            )
            signals["has_reviews"] = any(
                ind in text_lower
                for ind in ["review", "testimonial", "rating", "stars"]
            )

        # Headings
        for level in range(1, 7):
            signals["heading_count"] += len(soup.find_all(f"h{level}"))

        # Schema
        scripts = soup.find_all("script", {"type": "application/ld+json"})
        if scripts:
            signals["has_schema"] = True
            for script in scripts:
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict) and "@type" in data:
                        signals["schema_types"].append(data["@type"])
                except (json.JSONDecodeError, TypeError):
                    pass

        # Links
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("http") and base_url not in href:
                signals["external_links"] += 1
            else:
                signals["internal_links"] += 1

        # About page link
        signals["has_about_page"] = bool(
            soup.find_all("a", href=re.compile(r"about|team|who-we-are", re.I))
        )

        # Meta description
        meta = soup.find("meta", attrs={"name": "description"})
        if meta and meta.get("content"):
            signals["meta_description_length"] = len(meta["content"])

        # Images with alt
        imgs = soup.find_all("img")
        signals["images_with_alt"] = sum(1 for img in imgs if img.get("alt"))

        # Estimate citation rate heuristic
        signals["estimated_citation_rate"] = self._estimate_citation_rate(signals)

        return signals

    def _calculate_geo_score(self, signals: dict) -> float:
        score = 0.0
        if not signals["fetch_success"]:
            return 0.0

        # Content depth (20 pts)
        if signals["word_count"] >= 1000:
            score += 20
        elif signals["word_count"] >= 500:
            score += 12
        elif signals["word_count"] >= 200:
            score += 6

        # Structure (15 pts)
        score += min(15, signals["heading_count"] * 2)

        # Schema (20 pts)
        if signals["has_schema"]:
            score += 10 + min(10, len(signals["schema_types"]) * 3)

        # FAQ (10 pts)
        if signals["has_faq"]:
            score += 10

        # Authority (15 pts)
        if signals["has_author_info"]:
            score += 5
        if signals["has_about_page"]:
            score += 5
        if signals["external_links"] >= 3:
            score += 5

        # Data quality (10 pts)
        if signals["has_statistics"]:
            score += 5
        if signals["has_lists"]:
            score += 5

        # Meta (10 pts)
        if signals["meta_description_length"] > 100:
            score += 10
        elif signals["meta_description_length"] > 50:
            score += 5

        return min(score, 100.0)

    def _estimate_citation_rate(self, signals: dict) -> float:
        rate = 0.0
        if signals["word_count"] > 500:
            rate += 15
        if signals["has_schema"]:
            rate += 20
        if signals["has_faq"]:
            rate += 15
        if signals["has_statistics"]:
            rate += 10
        if signals["has_author_info"]:
            rate += 10
        if signals["has_reviews"]:
            rate += 10
        if signals["external_links"] >= 3:
            rate += 10
        if signals["meta_description_length"] > 100:
            rate += 10
        return min(rate, 100.0)

    def _identify_strengths(self, competitor: dict, business: dict) -> list[dict]:
        strengths = []
        comparisons = [
            ("word_count", "Content Depth", "More comprehensive content"),
            ("heading_count", "Content Structure", "Better organized content"),
            ("external_links", "Authority Links", "More external authority references"),
        ]
        for key, label, desc in comparisons:
            if competitor.get(key, 0) > business.get(key, 0) * 1.2:
                strengths.append({"area": label, "description": desc, "value": competitor.get(key, 0)})

        if competitor.get("has_schema") and not business.get("has_schema"):
            strengths.append({"area": "Schema Markup", "description": "Has structured data markup", "value": True})
        if competitor.get("has_faq") and not business.get("has_faq"):
            strengths.append({"area": "FAQ Content", "description": "Has FAQ section for AI engines", "value": True})

        return strengths

    def _identify_weaknesses(self, competitor: dict, business: dict) -> list[dict]:
        weaknesses = []
        comparisons = [
            ("word_count", "Content Depth", "Less content than your site"),
            ("heading_count", "Content Structure", "Weaker content organization"),
            ("external_links", "Authority Links", "Fewer authority references"),
        ]
        for key, label, desc in comparisons:
            if competitor.get(key, 0) < business.get(key, 0) * 0.8:
                weaknesses.append({"area": label, "description": desc, "value": competitor.get(key, 0)})

        if not competitor.get("has_schema") and business.get("has_schema"):
            weaknesses.append({"area": "Schema Markup", "description": "Missing structured data", "value": False})
        if not competitor.get("has_faq") and business.get("has_faq"):
            weaknesses.append({"area": "FAQ Content", "description": "No FAQ section", "value": False})

        return weaknesses

    def _generate_insights(self, business_signals: dict, business_score: float, competitors: list[dict]) -> list[dict]:
        insights = []
        comp_scores = [c["geo_score"] for c in competitors]
        avg_comp_score = sum(comp_scores) / len(comp_scores) if comp_scores else 0

        if business_score > avg_comp_score:
            insights.append({
                "type": "positive",
                "title": "Above Average GEO Score",
                "message": f"Your GEO score ({business_score:.0f}) is above your competitor average ({avg_comp_score:.0f})",
                "priority": "info",
            })
        else:
            gap = avg_comp_score - business_score
            insights.append({
                "type": "opportunity",
                "title": "GEO Score Gap",
                "message": f"Your GEO score ({business_score:.0f}) is {gap:.0f} points below competitor average ({avg_comp_score:.0f})",
                "priority": "high",
            })

        # Feature gap analysis
        comp_with_faq = sum(1 for c in competitors if c.get("comparison_data", {}).get("has_faq"))
        if comp_with_faq > len(competitors) / 2 and not business_signals.get("has_faq"):
            insights.append({
                "type": "gap",
                "title": "FAQ Gap",
                "message": f"{comp_with_faq} of {len(competitors)} competitors have FAQ sections. Adding one could significantly boost your AI visibility.",
                "priority": "high",
            })

        comp_with_schema = sum(1 for c in competitors if c.get("comparison_data", {}).get("schema_types"))
        if comp_with_schema > len(competitors) / 2 and not business_signals.get("has_schema"):
            insights.append({
                "type": "gap",
                "title": "Schema Markup Gap",
                "message": f"{comp_with_schema} competitors use schema markup. This is critical for AI engine visibility.",
                "priority": "critical",
            })

        return insights
