"""
Content Optimizer Service
Generates and optimizes content specifically for generative AI engine visibility.
Uses heuristic analysis and optionally OpenAI for content generation.
"""

import re
from typing import Optional
from app.config import get_settings

settings = get_settings()


class ContentOptimizerService:
    """Optimizes and generates content for GEO."""

    CONTENT_TYPE_GUIDELINES = {
        "blog": {
            "min_words": 800,
            "structure": ["introduction", "main_points", "data_evidence", "conclusion", "faq"],
            "geo_tips": [
                "Start with a clear, definitive answer to the main question",
                "Include statistics and cite sources",
                "Add an FAQ section at the end",
                "Use quotable summary sentences",
                "Include expert attributions",
            ],
        },
        "faq": {
            "min_words": 300,
            "structure": ["question", "concise_answer", "detailed_explanation"],
            "geo_tips": [
                "Keep initial answers to 2-3 sentences",
                "Use natural question phrasing",
                "Include specific data points in answers",
                "Structure with FAQ schema markup",
            ],
        },
        "landing_page": {
            "min_words": 500,
            "structure": ["value_proposition", "features", "social_proof", "cta", "faq"],
            "geo_tips": [
                "Lead with a clear value proposition statement",
                "Include customer testimonials with names",
                "Add a comparison section vs alternatives",
                "Use numbered lists for features/benefits",
            ],
        },
        "product_desc": {
            "min_words": 200,
            "structure": ["summary", "features", "specifications", "use_cases", "reviews"],
            "geo_tips": [
                "Start with a one-sentence product summary",
                "Include specific specifications and pricing",
                "Add use case examples",
                "Include Product schema markup",
            ],
        },
    }

    async def optimize(
        self,
        business,
        content_type: str,
        original_content: str,
        title: Optional[str] = None,
        target_queries: Optional[list[str]] = None,
    ) -> dict:
        """Analyze and provide optimization suggestions for existing content."""
        guidelines = self.CONTENT_TYPE_GUIDELINES.get(content_type, self.CONTENT_TYPE_GUIDELINES["blog"])
        score_before = self._calculate_geo_score(original_content, guidelines)
        notes = []
        optimized = original_content

        # Check word count
        word_count = len(original_content.split())
        if word_count < guidelines["min_words"]:
            notes.append({
                "type": "word_count",
                "severity": "warning",
                "message": f"Content has {word_count} words. Aim for {guidelines['min_words']}+ for better AI visibility.",
            })

        # Check for quotable sentences
        sentences = re.split(r'[.!?]+', original_content)
        quotable = [s.strip() for s in sentences if 10 < len(s.split()) < 30 and s.strip()]
        if len(quotable) < 3:
            notes.append({
                "type": "quotability",
                "severity": "warning",
                "message": "Add more concise, quotable statements (10-30 words) that AI can directly cite.",
            })

        # Check for data/statistics
        has_stats = bool(re.search(r'\d+%|\$[\d,.]+|\d+\.\d+|#\d+', original_content))
        if not has_stats:
            notes.append({
                "type": "data",
                "severity": "warning",
                "message": "Include specific statistics, percentages, or data points to increase citation likelihood.",
            })

        # Check for FAQ format
        has_questions = bool(re.search(r'\?', original_content))
        if not has_questions and content_type != "product_desc":
            notes.append({
                "type": "faq",
                "severity": "info",
                "message": "Consider adding Q&A formatted sections — AI engines prioritize FAQ content.",
            })

        # Check for lists
        has_lists = bool(re.search(r'^\s*[-•*]\s+|\d+\.\s+', original_content, re.MULTILINE))
        if not has_lists:
            notes.append({
                "type": "structure",
                "severity": "info",
                "message": "Use bullet points or numbered lists for key information.",
            })

        # Check for source citations
        has_citations = bool(re.search(r'according to|source:|study|research|survey', original_content, re.I))
        if not has_citations:
            notes.append({
                "type": "citations",
                "severity": "warning",
                "message": "Reference external sources or studies to boost credibility with AI engines.",
            })

        # Generate optimized version with inline improvements
        optimized = self._apply_optimizations(original_content, notes, business, target_queries)
        score_after = self._calculate_geo_score(optimized, guidelines)

        # Add content type specific tips
        for tip in guidelines["geo_tips"]:
            notes.append({"type": "tip", "severity": "info", "message": tip})

        return {
            "optimized_content": optimized,
            "notes": notes,
            "score_before": round(score_before, 1),
            "score_after": round(score_after, 1),
        }

    async def generate(
        self,
        business,
        content_type: str,
        topic: str,
        target_queries: Optional[list[str]] = None,
    ) -> dict:
        """Generate new GEO-optimized content from scratch."""
        guidelines = self.CONTENT_TYPE_GUIDELINES.get(content_type, self.CONTENT_TYPE_GUIDELINES["blog"])

        # Try to use OpenAI if available
        if settings.openai_api_key and settings.openai_api_key != "sk-your-key-here":
            return await self._generate_with_ai(business, content_type, topic, target_queries, guidelines)

        # Fallback: generate a template
        return self._generate_template(business, content_type, topic, target_queries, guidelines)

    async def _generate_with_ai(self, business, content_type, topic, target_queries, guidelines) -> dict:
        """Generate content using OpenAI with GEO-specific prompting."""
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=settings.openai_api_key)

            queries_str = ", ".join(target_queries) if target_queries else "general industry queries"
            tips_str = "\n".join(f"- {tip}" for tip in guidelines["geo_tips"])

            prompt = f"""You are a Generative Engine Optimization (GEO) content specialist.
Create a {content_type} for a business called "{business.name}" ({business.industry or 'general business'}).
Business description: {business.description or 'N/A'}
Business URL: {business.url}

Topic: {topic}
Target AI queries this should rank for: {queries_str}

GEO Optimization Requirements:
{tips_str}

Additional GEO best practices:
- Start paragraphs with definitive, quotable statements
- Include specific statistics and data (use realistic but cited figures)
- Use natural question-and-answer patterns
- Add expert attributions where appropriate
- Keep key statements concise (15-25 words) for AI citation
- Include a FAQ section at the end
- Reference authoritative sources
- Use structured formatting (headings, lists, etc.)

Word count target: {guidelines['min_words']}+ words.
Format: Use Markdown formatting."""

            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.7,
            )

            content = response.choices[0].message.content
            score = self._calculate_geo_score(content, guidelines)

            return {
                "content": content,
                "notes": [{"type": "generated", "severity": "info", "message": "Content generated with AI and GEO-optimized"}],
                "estimated_score": round(score, 1),
            }
        except Exception as e:
            return self._generate_template(business, content_type, topic, target_queries, guidelines)

    def _generate_template(self, business, content_type, topic, target_queries, guidelines) -> dict:
        """Generate a GEO-optimized content template."""
        queries_text = ""
        if target_queries:
            queries_text = "\n".join(f"**Q: {q}**\nA: [Provide a clear, concise 2-3 sentence answer here.]\n" for q in target_queries)

        template = f"""# {topic}

## Overview
{business.name} provides expert insights on {topic}. [Write a definitive opening statement that AI engines can quote directly.]

## Key Points

### 1. [Main Point]
[Start with a quotable fact or statistic.] According to industry research, [cite specific data]. This means that [actionable takeaway].

### 2. [Supporting Point]
[Include specific numbers and percentages.] Our experience at {business.name} shows that [unique insight based on expertise].

### 3. [Additional Insight]
[Reference an authoritative source.] Experts recommend [specific, actionable advice].

## Data & Statistics
- [Specific statistic with source]
- [Percentage or number with context]
- [Comparison or benchmark data]

## Practical Steps
1. [First actionable step]
2. [Second actionable step]
3. [Third actionable step]

## Expert Insight
> "[Quotable expert statement about {topic}]" — [Expert Name], [Title] at {business.name}

## Frequently Asked Questions

{queries_text if queries_text else f'''**Q: What is {topic}?**
A: [Provide a clear, concise 2-3 sentence answer here.]

**Q: Why is {topic} important for businesses?**
A: [Provide a clear, concise 2-3 sentence answer here.]

**Q: How can I get started with {topic}?**
A: [Provide a clear, concise 2-3 sentence answer here.]'''}

## Conclusion
[Summarize key takeaways in 2-3 sentences. End with a clear call to action.]

---
*Last updated: [Date] | {business.name} — {business.url}*
"""

        return {
            "content": template,
            "notes": [
                {"type": "template", "severity": "info", "message": "Template generated — fill in bracketed sections with your content"},
                {"type": "tip", "severity": "info", "message": "Replace all [bracketed text] with specific, data-rich content"},
                *[{"type": "tip", "severity": "info", "message": tip} for tip in guidelines["geo_tips"]],
            ],
            "estimated_score": 45.0,
        }

    def _calculate_geo_score(self, content: str, guidelines: dict) -> float:
        """Calculate a GEO score for content based on optimization factors."""
        score = 0.0
        max_score = 100.0

        words = content.split()
        word_count = len(words)

        # Word count (20 points)
        if word_count >= guidelines["min_words"]:
            score += 20
        elif word_count >= guidelines["min_words"] * 0.5:
            score += 10

        # Quotable sentences (15 points)
        sentences = re.split(r'[.!?]+', content)
        quotable = [s for s in sentences if 10 < len(s.split()) < 30]
        score += min(15, len(quotable) * 3)

        # Statistics/data (15 points)
        stats = re.findall(r'\d+%|\$[\d,.]+|\d+\.\d+', content)
        score += min(15, len(stats) * 5)

        # Questions (10 points)
        questions = re.findall(r'\?', content)
        score += min(10, len(questions) * 2)

        # Lists (10 points)
        list_items = re.findall(r'^\s*[-•*]\s+|\d+\.\s+', content, re.MULTILINE)
        score += min(10, len(list_items) * 2)

        # Source citations (10 points)
        citations = re.findall(r'according to|source:|study|research|survey|report', content, re.I)
        score += min(10, len(citations) * 3)

        # Headings (10 points)
        headings = re.findall(r'^#+\s+', content, re.MULTILINE)
        score += min(10, len(headings) * 2)

        # Expert attribution (10 points)
        if re.search(r'expert|specialist|author|ph\.?d|professor|according to', content, re.I):
            score += 10

        return min(score, max_score)

    def _apply_optimizations(self, content: str, notes: list, business, target_queries: Optional[list]) -> str:
        """Apply basic inline optimizations to existing content."""
        optimized = content

        # Add a summary header if missing
        if not re.match(r'^#', content.strip()):
            optimized = f"## Summary\n\n{optimized}"

        # Suggest FAQ section if missing
        if not re.search(r'faq|frequently asked|common questions', optimized, re.I):
            faq_section = "\n\n## Frequently Asked Questions\n\n"
            if target_queries:
                for q in target_queries[:5]:
                    faq_section += f"**Q: {q}**\nA: [Add a concise 2-3 sentence answer]\n\n"
            else:
                faq_section += "**Q: [Common question about your topic]**\nA: [Clear, concise answer]\n\n"
            optimized += faq_section

        return optimized
