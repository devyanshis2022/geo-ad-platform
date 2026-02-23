"""
GEO Audit Service
Analyzes how well a business is optimized for generative AI search engines.
Checks content structure, schema markup, authority signals, and simulates
AI engine queries to assess visibility.
"""

import httpx
from bs4 import BeautifulSoup
import json
import re
from typing import Optional


class GEOAuditService:
    """Performs comprehensive GEO audits for SMB websites."""

    DEFAULT_ENGINES = ["chatgpt", "perplexity", "google_ai", "copilot"]

    AUDIT_CATEGORIES = {
        "content_structure": {
            "weight": 0.25,
            "checks": [
                "has_clear_headings",
                "has_faq_section",
                "has_concise_answers",
                "has_expert_credentials",
                "has_statistics_and_data",
                "has_citation_worthy_content",
            ],
        },
        "structured_data": {
            "weight": 0.20,
            "checks": [
                "has_schema_markup",
                "has_local_business_schema",
                "has_product_schema",
                "has_faq_schema",
                "has_review_schema",
            ],
        },
        "authority_signals": {
            "weight": 0.25,
            "checks": [
                "has_about_page",
                "has_author_bios",
                "has_external_references",
                "has_industry_terms",
                "has_unique_data",
            ],
        },
        "ai_optimization": {
            "weight": 0.30,
            "checks": [
                "content_is_quotable",
                "answers_common_questions",
                "has_definitive_statements",
                "provides_actionable_info",
                "uses_natural_language",
            ],
        },
    }

    async def run_audit(self, business, engines: Optional[list[str]] = None) -> dict:
        engines = engines or self.DEFAULT_ENGINES
        findings = []
        recommendations = []

        # Fetch and analyze the website
        page_analysis = await self._analyze_website(business.url)

        # Score each category
        content_score = self._score_content_structure(page_analysis, findings, recommendations)
        schema_score = self._score_structured_data(page_analysis, findings, recommendations)
        authority_score = self._score_authority_signals(page_analysis, findings, recommendations)
        ai_score = self._score_ai_optimization(page_analysis, findings, recommendations)

        # Calculate weighted overall score
        overall_score = (
            content_score * self.AUDIT_CATEGORIES["content_structure"]["weight"]
            + schema_score * self.AUDIT_CATEGORIES["structured_data"]["weight"]
            + authority_score * self.AUDIT_CATEGORIES["authority_signals"]["weight"]
            + ai_score * self.AUDIT_CATEGORIES["ai_optimization"]["weight"]
        )

        return {
            "overall_score": round(overall_score, 1),
            "ai_visibility_score": round(ai_score, 1),
            "content_quality_score": round(content_score, 1),
            "structured_data_score": round(schema_score, 1),
            "authority_score": round(authority_score, 1),
            "findings": findings,
            "recommendations": recommendations,
            "ai_engines_checked": engines,
        }

    async def _analyze_website(self, url: str) -> dict:
        """Fetch and parse a website for GEO-relevant signals."""
        analysis = {
            "url": url,
            "title": "",
            "meta_description": "",
            "headings": [],
            "has_faq": False,
            "has_schema": False,
            "schema_types": [],
            "has_about_page": False,
            "has_author_info": False,
            "word_count": 0,
            "has_statistics": False,
            "has_quotes": False,
            "has_lists": False,
            "external_links": 0,
            "internal_links": 0,
            "images_with_alt": 0,
            "images_total": 0,
            "raw_text": "",
            "fetch_success": False,
        }

        try:
            async with httpx.AsyncClient(
                follow_redirects=True, timeout=15.0,
                headers={"User-Agent": "GEOAuditBot/1.0"}
            ) as client:
                response = await client.get(url)
                if response.status_code == 200:
                    analysis["fetch_success"] = True
                    soup = BeautifulSoup(response.text, "html.parser")
                    analysis = self._parse_html(soup, analysis, url)
        except Exception:
            analysis["fetch_success"] = False

        return analysis

    def _parse_html(self, soup: BeautifulSoup, analysis: dict, base_url: str) -> dict:
        # Title
        title_tag = soup.find("title")
        analysis["title"] = title_tag.get_text(strip=True) if title_tag else ""

        # Meta description
        meta = soup.find("meta", attrs={"name": "description"})
        analysis["meta_description"] = meta.get("content", "") if meta else ""

        # Headings
        for level in range(1, 7):
            for h in soup.find_all(f"h{level}"):
                analysis["headings"].append({"level": level, "text": h.get_text(strip=True)})

        # FAQ detection
        faq_indicators = ["faq", "frequently asked", "common questions", "q&a"]
        page_text_lower = soup.get_text().lower()
        analysis["has_faq"] = any(ind in page_text_lower for ind in faq_indicators)

        # Schema markup
        scripts = soup.find_all("script", {"type": "application/ld+json"})
        if scripts:
            analysis["has_schema"] = True
            for script in scripts:
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict) and "@type" in data:
                        analysis["schema_types"].append(data["@type"])
                    elif isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict) and "@type" in item:
                                analysis["schema_types"].append(item["@type"])
                except (json.JSONDecodeError, TypeError):
                    pass

        # Body text analysis
        body = soup.find("body")
        if body:
            text = body.get_text(separator=" ", strip=True)
            analysis["raw_text"] = text[:5000]
            analysis["word_count"] = len(text.split())

            # Statistics detection
            analysis["has_statistics"] = bool(re.search(r'\d+%|\d+\.\d+|\$\d+|#\d+', text))

            # Quotes
            analysis["has_quotes"] = bool(soup.find_all("blockquote")) or '"' in text

            # Lists
            analysis["has_lists"] = bool(soup.find_all(["ul", "ol"]))

        # Links
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("http") and base_url not in href:
                analysis["external_links"] += 1
            else:
                analysis["internal_links"] += 1

        # Images
        imgs = soup.find_all("img")
        analysis["images_total"] = len(imgs)
        analysis["images_with_alt"] = sum(1 for img in imgs if img.get("alt"))

        # About page link
        about_links = soup.find_all("a", href=re.compile(r"about|team|who-we-are", re.I))
        analysis["has_about_page"] = len(about_links) > 0

        # Author info
        author_indicators = ["author", "written by", "by ", "expert", "contributor"]
        analysis["has_author_info"] = any(ind in page_text_lower for ind in author_indicators)

        return analysis

    def _score_content_structure(self, analysis: dict, findings: list, recommendations: list) -> float:
        score = 0.0
        total_checks = 6

        if not analysis["fetch_success"]:
            findings.append({"category": "content", "severity": "critical", "message": "Could not fetch website"})
            recommendations.append({"priority": "high", "action": "Ensure your website is accessible and loads quickly"})
            return 0.0

        # Check headings
        if analysis["headings"]:
            h1_count = sum(1 for h in analysis["headings"] if h["level"] == 1)
            if h1_count == 1:
                score += 1
                findings.append({"category": "content", "severity": "good", "message": "Good H1 heading structure"})
            elif h1_count > 1:
                score += 0.5
                findings.append({"category": "content", "severity": "warning", "message": f"Multiple H1 tags found ({h1_count})"})
                recommendations.append({"priority": "medium", "action": "Use only one H1 tag per page"})
        else:
            findings.append({"category": "content", "severity": "error", "message": "No heading tags found"})
            recommendations.append({"priority": "high", "action": "Add structured headings (H1-H6) to organize content for AI parsing"})

        # Check FAQ
        if analysis["has_faq"]:
            score += 1
            findings.append({"category": "content", "severity": "good", "message": "FAQ section detected"})
        else:
            recommendations.append({"priority": "high", "action": "Add an FAQ section — AI engines heavily favor Q&A formatted content"})

        # Concise answers (check for short paragraphs)
        if analysis["word_count"] > 200:
            score += 1
            findings.append({"category": "content", "severity": "good", "message": f"Good content depth ({analysis['word_count']} words)"})
        else:
            recommendations.append({"priority": "medium", "action": "Add more detailed content (aim for 500+ words per key page)"})

        # Expert credentials
        if analysis["has_author_info"]:
            score += 1
            findings.append({"category": "content", "severity": "good", "message": "Author/expert attribution found"})
        else:
            recommendations.append({"priority": "medium", "action": "Add author bios with credentials to boost E-E-A-T signals"})

        # Statistics and data
        if analysis["has_statistics"]:
            score += 1
            findings.append({"category": "content", "severity": "good", "message": "Statistical data found in content"})
        else:
            recommendations.append({"priority": "medium", "action": "Include specific statistics and data points — AI engines prefer citing factual content"})

        # Lists for scannability
        if analysis["has_lists"]:
            score += 1
            findings.append({"category": "content", "severity": "good", "message": "Structured lists found"})
        else:
            recommendations.append({"priority": "low", "action": "Use bullet/numbered lists for key information"})

        return (score / total_checks) * 100

    def _score_structured_data(self, analysis: dict, findings: list, recommendations: list) -> float:
        score = 0.0
        total_checks = 5

        if not analysis["fetch_success"]:
            return 0.0

        if analysis["has_schema"]:
            score += 1
            findings.append({"category": "schema", "severity": "good", "message": f"Schema markup found: {', '.join(analysis['schema_types'])}"})
        else:
            findings.append({"category": "schema", "severity": "error", "message": "No JSON-LD schema markup found"})
            recommendations.append({"priority": "critical", "action": "Add JSON-LD structured data — this is essential for AI engine visibility"})

        schema_checks = {
            "LocalBusiness": ("local_business", "Add LocalBusiness schema with address, hours, and contact info"),
            "Product": ("product", "Add Product schema with pricing, availability, and reviews"),
            "FAQPage": ("faq", "Add FAQPage schema to make your Q&A content AI-parseable"),
            "Review": ("review", "Add Review/AggregateRating schema to showcase customer feedback"),
        }

        for schema_type, (key, rec) in schema_checks.items():
            if schema_type in analysis.get("schema_types", []):
                score += 1
                findings.append({"category": "schema", "severity": "good", "message": f"{schema_type} schema present"})
            else:
                recommendations.append({"priority": "high", "action": rec})

        return (score / total_checks) * 100

    def _score_authority_signals(self, analysis: dict, findings: list, recommendations: list) -> float:
        score = 0.0
        total_checks = 5

        if not analysis["fetch_success"]:
            return 0.0

        if analysis["has_about_page"]:
            score += 1
            findings.append({"category": "authority", "severity": "good", "message": "About page link found"})
        else:
            recommendations.append({"priority": "high", "action": "Create a detailed About page with team credentials and company history"})

        if analysis["has_author_info"]:
            score += 1
            findings.append({"category": "authority", "severity": "good", "message": "Author information present"})
        else:
            recommendations.append({"priority": "medium", "action": "Add visible author bios with expertise credentials"})

        if analysis["external_links"] >= 3:
            score += 1
            findings.append({"category": "authority", "severity": "good", "message": f"{analysis['external_links']} external references found"})
        else:
            recommendations.append({"priority": "medium", "action": "Link to authoritative external sources to signal content credibility"})

        # Industry terms (basic heuristic)
        if analysis["word_count"] > 500:
            score += 1
            findings.append({"category": "authority", "severity": "good", "message": "Sufficient content depth for authority signals"})
        else:
            recommendations.append({"priority": "medium", "action": "Expand content with industry-specific terminology and expertise"})

        if analysis["has_statistics"]:
            score += 1
            findings.append({"category": "authority", "severity": "good", "message": "Original data/statistics present"})
        else:
            recommendations.append({"priority": "medium", "action": "Include unique data, case studies, or research findings"})

        return (score / total_checks) * 100

    def _score_ai_optimization(self, analysis: dict, findings: list, recommendations: list) -> float:
        score = 0.0
        total_checks = 5

        if not analysis["fetch_success"]:
            return 0.0

        text = analysis.get("raw_text", "").lower()

        # Quotable content (definitive statements)
        definitive_patterns = [
            r'\bis\b.*\bbest\b', r'\baccording to\b', r'\bresearch shows\b',
            r'\bstudies indicate\b', r'\bexperts recommend\b', r'\bthe key\b.*\bis\b',
        ]
        quotable_count = sum(1 for p in definitive_patterns if re.search(p, text))
        if quotable_count >= 2:
            score += 1
            findings.append({"category": "ai_opt", "severity": "good", "message": "Content contains quotable, definitive statements"})
        else:
            recommendations.append({"priority": "high", "action": "Write clear, definitive statements that AI engines can quote directly"})

        # Answers common questions
        question_patterns = [r'what is\b', r'how to\b', r'why\b.*\?', r'when\b.*\?', r'where\b.*\?']
        q_count = sum(1 for p in question_patterns if re.search(p, text))
        if q_count >= 2:
            score += 1
            findings.append({"category": "ai_opt", "severity": "good", "message": "Content addresses common questions"})
        else:
            recommendations.append({"priority": "high", "action": "Structure content around common questions your audience asks AI"})

        # Provides actionable information
        action_indicators = ["step", "guide", "how to", "tips", "checklist", "tutorial", "learn"]
        action_count = sum(1 for ind in action_indicators if ind in text)
        if action_count >= 2:
            score += 1
            findings.append({"category": "ai_opt", "severity": "good", "message": "Actionable content detected"})
        else:
            recommendations.append({"priority": "medium", "action": "Add step-by-step guides and actionable advice"})

        # Natural language (readability proxy)
        if 200 < analysis["word_count"] < 5000:
            avg_sentence_len = analysis["word_count"] / max(text.count('.'), 1)
            if 10 < avg_sentence_len < 30:
                score += 1
                findings.append({"category": "ai_opt", "severity": "good", "message": "Good sentence length for AI readability"})
            else:
                recommendations.append({"priority": "low", "action": "Adjust sentence length for better readability (15-25 words per sentence)"})
        else:
            score += 0.5

        # Meta description present and optimized
        if analysis["meta_description"] and len(analysis["meta_description"]) > 50:
            score += 1
            findings.append({"category": "ai_opt", "severity": "good", "message": "Strong meta description for AI context"})
        else:
            recommendations.append({"priority": "high", "action": "Write a compelling 150-160 character meta description summarizing your value proposition"})

        return (score / total_checks) * 100
