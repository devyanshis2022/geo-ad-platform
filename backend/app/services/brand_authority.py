"""
Brand Authority Service
Calculates a composite authority score based on trust, expertise, and prominence
signals across AI-indexed sources. Maps to Google's E-E-A-T framework adapted for GEO.
"""

import httpx
from bs4 import BeautifulSoup
import json
import re
from typing import Optional


class BrandAuthorityService:
    """Calculates brand authority score for GEO optimization."""

    # E-E-A-T adapted for Generative Engines
    SIGNAL_WEIGHTS = {
        "trust": 0.35,       # Trust signals (reviews, SSL, transparency)
        "expertise": 0.35,   # Expertise signals (credentials, content depth)
        "prominence": 0.30,  # Prominence signals (mentions, backlinks, social)
    }

    async def calculate(self, business) -> dict:
        """Calculate comprehensive brand authority score."""
        signals = []

        # Gather signals from multiple sources
        website_signals = await self._analyze_website_authority(business)
        signals.extend(website_signals)

        # Calculate category scores
        trust_signals = [s for s in signals if s["signal_type"] in ("review", "trust")]
        expertise_signals = [s for s in signals if s["signal_type"] in ("expertise", "credential")]
        prominence_signals = [s for s in signals if s["signal_type"] in ("mention", "backlink", "social")]

        trust_score = self._average_score(trust_signals)
        expertise_score = self._average_score(expertise_signals)
        prominence_score = self._average_score(prominence_signals)

        # Weighted overall score
        overall_score = (
            trust_score * self.SIGNAL_WEIGHTS["trust"]
            + expertise_score * self.SIGNAL_WEIGHTS["expertise"]
            + prominence_score * self.SIGNAL_WEIGHTS["prominence"]
        )

        recommendations = self._generate_recommendations(
            trust_score, expertise_score, prominence_score, signals
        )

        return {
            "overall_score": round(overall_score, 1),
            "trust_score": round(trust_score, 1),
            "expertise_score": round(expertise_score, 1),
            "prominence_score": round(prominence_score, 1),
            "signals": [
                {
                    "source": s["source"],
                    "signal_type": s["signal_type"],
                    "score": s["score"],
                    "details": s["details"],
                    "url": s.get("url"),
                }
                for s in signals
            ],
            "recommendations": recommendations,
            "score_breakdown": {
                "trust": {
                    "score": round(trust_score, 1),
                    "weight": self.SIGNAL_WEIGHTS["trust"],
                    "weighted_score": round(trust_score * self.SIGNAL_WEIGHTS["trust"], 1),
                    "signals_count": len(trust_signals),
                },
                "expertise": {
                    "score": round(expertise_score, 1),
                    "weight": self.SIGNAL_WEIGHTS["expertise"],
                    "weighted_score": round(expertise_score * self.SIGNAL_WEIGHTS["expertise"], 1),
                    "signals_count": len(expertise_signals),
                },
                "prominence": {
                    "score": round(prominence_score, 1),
                    "weight": self.SIGNAL_WEIGHTS["prominence"],
                    "weighted_score": round(prominence_score * self.SIGNAL_WEIGHTS["prominence"], 1),
                    "signals_count": len(prominence_signals),
                },
            },
        }

    async def _analyze_website_authority(self, business) -> list[dict]:
        """Analyze the business website for authority signals."""
        signals = []

        try:
            async with httpx.AsyncClient(
                follow_redirects=True, timeout=15.0,
                headers={"User-Agent": "GEOAuthorityBot/1.0"}
            ) as client:
                response = await client.get(business.url)

                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, "html.parser")

                    # SSL/HTTPS check
                    is_https = business.url.startswith("https")
                    signals.append({
                        "source": "Website",
                        "signal_type": "trust",
                        "score": 80.0 if is_https else 20.0,
                        "details": "HTTPS enabled" if is_https else "No HTTPS — critical for trust",
                        "url": business.url,
                    })

                    # Privacy policy / Terms
                    has_privacy = bool(soup.find("a", href=re.compile(r"privacy|terms|policy", re.I)))
                    signals.append({
                        "source": "Website",
                        "signal_type": "trust",
                        "score": 70.0 if has_privacy else 15.0,
                        "details": "Privacy/Terms pages linked" if has_privacy else "No privacy policy or terms visible",
                        "url": business.url,
                    })

                    # Contact information
                    text_lower = soup.get_text().lower()
                    has_contact = any(
                        ind in text_lower
                        for ind in ["contact", "email", "phone", "call us", "reach us"]
                    )
                    signals.append({
                        "source": "Website",
                        "signal_type": "trust",
                        "score": 75.0 if has_contact else 20.0,
                        "details": "Contact information present" if has_contact else "No visible contact information",
                        "url": business.url,
                    })

                    # Reviews/testimonials
                    has_reviews = any(
                        ind in text_lower
                        for ind in ["review", "testimonial", "rating", "customer says", "clients say"]
                    )
                    signals.append({
                        "source": "Website",
                        "signal_type": "review",
                        "score": 65.0 if has_reviews else 10.0,
                        "details": "Customer reviews/testimonials found" if has_reviews else "No reviews or testimonials visible",
                        "url": business.url,
                    })

                    # About page / Team page
                    has_about = bool(soup.find("a", href=re.compile(r"about|team|our-story", re.I)))
                    signals.append({
                        "source": "Website",
                        "signal_type": "expertise",
                        "score": 70.0 if has_about else 15.0,
                        "details": "About/Team page available" if has_about else "No about page found",
                        "url": business.url,
                    })

                    # Author credentials
                    has_credentials = any(
                        ind in text_lower
                        for ind in ["ph.d", "certified", "licensed", "years of experience", "expert", "specialist"]
                    )
                    signals.append({
                        "source": "Website",
                        "signal_type": "credential",
                        "score": 80.0 if has_credentials else 20.0,
                        "details": "Professional credentials displayed" if has_credentials else "No visible expertise credentials",
                        "url": business.url,
                    })

                    # Content depth as expertise signal
                    word_count = len(soup.get_text().split())
                    content_score = min(85.0, word_count / 20)
                    signals.append({
                        "source": "Website",
                        "signal_type": "expertise",
                        "score": content_score,
                        "details": f"Content depth: {word_count} words ({self._content_depth_label(word_count)})",
                        "url": business.url,
                    })

                    # Schema markup as expertise signal
                    has_schema = bool(soup.find_all("script", {"type": "application/ld+json"}))
                    signals.append({
                        "source": "Website",
                        "signal_type": "expertise",
                        "score": 75.0 if has_schema else 10.0,
                        "details": "Structured data (JSON-LD) present" if has_schema else "No structured data markup found",
                        "url": business.url,
                    })

                    # Social media links as prominence
                    social_patterns = ["twitter", "linkedin", "facebook", "instagram", "youtube", "x.com"]
                    social_count = sum(1 for p in social_patterns if p in str(soup))
                    social_score = min(80.0, social_count * 15)
                    signals.append({
                        "source": "Website",
                        "signal_type": "social",
                        "score": social_score,
                        "details": f"{social_count} social media profiles linked",
                        "url": business.url,
                    })

                    # External links (being cited by others indicator)
                    external_links = sum(
                        1 for a in soup.find_all("a", href=True)
                        if a["href"].startswith("http") and business.url not in a["href"]
                    )
                    signals.append({
                        "source": "Website",
                        "signal_type": "backlink",
                        "score": min(70.0, external_links * 5),
                        "details": f"{external_links} external references found",
                        "url": business.url,
                    })

                    # Blog / knowledge base
                    has_blog = bool(soup.find("a", href=re.compile(r"blog|news|articles|resources|learn", re.I)))
                    signals.append({
                        "source": "Website",
                        "signal_type": "mention",
                        "score": 65.0 if has_blog else 15.0,
                        "details": "Blog/Resource section linked" if has_blog else "No blog or knowledge base found",
                        "url": business.url,
                    })

                else:
                    signals.append({
                        "source": "Website",
                        "signal_type": "trust",
                        "score": 0.0,
                        "details": f"Website returned HTTP {response.status_code}",
                        "url": business.url,
                    })

        except Exception as e:
            signals.append({
                "source": "Website",
                "signal_type": "trust",
                "score": 0.0,
                "details": f"Could not analyze website: {str(e)[:100]}",
                "url": business.url,
            })

        return signals

    def _average_score(self, signals: list[dict]) -> float:
        if not signals:
            return 0.0
        return sum(s["score"] for s in signals) / len(signals)

    def _content_depth_label(self, word_count: int) -> str:
        if word_count >= 2000:
            return "excellent"
        elif word_count >= 1000:
            return "good"
        elif word_count >= 500:
            return "moderate"
        elif word_count >= 200:
            return "thin"
        return "minimal"

    def _generate_recommendations(
        self,
        trust_score: float,
        expertise_score: float,
        prominence_score: float,
        signals: list[dict],
    ) -> list[dict]:
        recommendations = []

        if trust_score < 50:
            recommendations.append({
                "category": "trust",
                "priority": "high",
                "action": "Improve trust signals: add HTTPS, privacy policy, visible contact info, and customer reviews",
            })

        if expertise_score < 50:
            recommendations.append({
                "category": "expertise",
                "priority": "high",
                "action": "Boost expertise: add author credentials, detailed about page, and structured data markup",
            })
            recommendations.append({
                "category": "expertise",
                "priority": "medium",
                "action": "Create in-depth content (1000+ words) demonstrating industry knowledge",
            })

        if prominence_score < 50:
            recommendations.append({
                "category": "prominence",
                "priority": "high",
                "action": "Increase prominence: build social media presence and earn external references",
            })
            recommendations.append({
                "category": "prominence",
                "priority": "medium",
                "action": "Start a blog or knowledge base to generate citable content",
            })

        # Signal-specific recommendations
        low_signals = [s for s in signals if s["score"] < 30]
        for signal in low_signals[:5]:
            if "HTTPS" in signal["details"]:
                recommendations.append({
                    "category": "trust",
                    "priority": "critical",
                    "action": "Enable HTTPS — this is non-negotiable for AI engine trust",
                })
            elif "privacy" in signal["details"].lower():
                recommendations.append({
                    "category": "trust",
                    "priority": "high",
                    "action": "Add a privacy policy and terms of service page",
                })
            elif "structured data" in signal["details"].lower():
                recommendations.append({
                    "category": "expertise",
                    "priority": "high",
                    "action": "Implement JSON-LD structured data for your business type",
                })
            elif "credential" in signal.get("signal_type", ""):
                recommendations.append({
                    "category": "expertise",
                    "priority": "medium",
                    "action": "Display professional certifications, awards, and years of experience",
                })

        return recommendations
