"""
Structured Data Generator Service
Generates JSON-LD schema markup optimized for AI engine parsing.
Supports LocalBusiness, Product, FAQ, Article, and Review schemas.
"""

import json
from typing import Optional


class StructuredDataService:
    """Generates and validates structured data for GEO optimization."""

    SCHEMA_TEMPLATES = {
        "LocalBusiness": {
            "@context": "https://schema.org",
            "@type": "LocalBusiness",
            "name": "",
            "url": "",
            "description": "",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "",
                "addressLocality": "",
                "addressRegion": "",
                "postalCode": "",
                "addressCountry": "",
            },
            "telephone": "",
            "openingHours": "",
            "priceRange": "",
            "image": "",
            "sameAs": [],
        },
        "Product": {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": "",
            "description": "",
            "url": "",
            "image": "",
            "brand": {"@type": "Brand", "name": ""},
            "offers": {
                "@type": "Offer",
                "price": "",
                "priceCurrency": "USD",
                "availability": "https://schema.org/InStock",
                "url": "",
            },
            "aggregateRating": {
                "@type": "AggregateRating",
                "ratingValue": "",
                "reviewCount": "",
            },
        },
        "FAQPage": {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [],
        },
        "Article": {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": "",
            "description": "",
            "url": "",
            "datePublished": "",
            "dateModified": "",
            "author": {"@type": "Person", "name": ""},
            "publisher": {
                "@type": "Organization",
                "name": "",
                "logo": {"@type": "ImageObject", "url": ""},
            },
            "image": "",
        },
        "Organization": {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": "",
            "url": "",
            "logo": "",
            "description": "",
            "sameAs": [],
            "contactPoint": {
                "@type": "ContactPoint",
                "telephone": "",
                "contactType": "customer service",
            },
        },
        "Review": {
            "@context": "https://schema.org",
            "@type": "Review",
            "itemReviewed": {"@type": "LocalBusiness", "name": ""},
            "author": {"@type": "Person", "name": ""},
            "reviewRating": {
                "@type": "Rating",
                "ratingValue": "",
                "bestRating": "5",
            },
            "reviewBody": "",
        },
    }

    # Recommended schema types by industry
    INDUSTRY_SCHEMAS = {
        "restaurant": ["LocalBusiness", "FAQPage", "Review", "Product"],
        "retail": ["Product", "LocalBusiness", "FAQPage", "Organization"],
        "healthcare": ["LocalBusiness", "FAQPage", "Article", "Organization"],
        "technology": ["Product", "Organization", "Article", "FAQPage"],
        "consulting": ["Organization", "Article", "FAQPage", "Review"],
        "education": ["Organization", "Article", "FAQPage"],
        "real_estate": ["LocalBusiness", "Product", "FAQPage", "Organization"],
        "default": ["LocalBusiness", "Organization", "FAQPage", "Article"],
    }

    async def generate(
        self,
        business,
        schema_types: Optional[list[str]] = None,
        page_content: Optional[str] = None,
    ) -> dict:
        """Generate structured data schemas for a business."""
        if not schema_types:
            industry = (business.industry or "default").lower().replace(" ", "_")
            schema_types = self.INDUSTRY_SCHEMAS.get(industry, self.INDUSTRY_SCHEMAS["default"])

        schemas = []
        for schema_type in schema_types:
            if schema_type in self.SCHEMA_TEMPLATES:
                schema = self._build_schema(schema_type, business, page_content)
                html_snippet = self._to_html_snippet(schema)
                validation = self.validate(schema)

                schemas.append({
                    "schema_type": schema_type,
                    "json_ld": schema,
                    "html_snippet": html_snippet,
                    "validation_status": validation["status"],
                    "recommendations": validation["recommendations"],
                })

        # Determine coverage
        all_types = set(self.SCHEMA_TEMPLATES.keys())
        implemented = set(schema_types)
        missing = list(all_types - implemented)

        coverage = len(implemented) / len(all_types) * 100 if all_types else 0

        return {
            "schemas": schemas,
            "coverage": round(coverage, 1),
            "missing_schemas": missing,
        }

    def _build_schema(self, schema_type: str, business, page_content: Optional[str]) -> dict:
        """Build a schema object populated with business data."""
        import copy
        schema = copy.deepcopy(self.SCHEMA_TEMPLATES[schema_type])

        if schema_type == "LocalBusiness":
            schema["name"] = business.name
            schema["url"] = business.url
            schema["description"] = business.description or f"{business.name} - {business.industry or 'business'}"
            if business.location:
                schema["address"]["addressLocality"] = business.location

        elif schema_type == "Product":
            schema["name"] = f"{business.name} Services"
            schema["description"] = business.description or ""
            schema["url"] = business.url
            schema["brand"]["name"] = business.name

        elif schema_type == "FAQPage":
            schema["mainEntity"] = self._generate_faq_entities(business, page_content)

        elif schema_type == "Article":
            schema["headline"] = f"About {business.name}"
            schema["description"] = business.description or ""
            schema["url"] = business.url
            schema["publisher"]["name"] = business.name

        elif schema_type == "Organization":
            schema["name"] = business.name
            schema["url"] = business.url
            schema["description"] = business.description or ""

        elif schema_type == "Review":
            schema["itemReviewed"]["name"] = business.name

        return schema

    def _generate_faq_entities(self, business, page_content: Optional[str]) -> list[dict]:
        """Generate FAQ schema entities based on business info."""
        faqs = []
        industry = business.industry or "our services"

        default_questions = [
            (f"What services does {business.name} offer?",
             f"{business.name} offers {business.description or industry + ' services'}. Visit {business.url} for more details."),
            (f"Where is {business.name} located?",
             f"{business.name} is located in {business.location or 'our service area'}. Contact us for more information."),
            (f"How can I contact {business.name}?",
             f"You can reach {business.name} through our website at {business.url} or visit our contact page."),
            (f"What makes {business.name} different?",
             f"{business.name} stands out through our commitment to quality {industry} and customer satisfaction."),
        ]

        for question, answer in default_questions:
            faqs.append({
                "@type": "Question",
                "name": question,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": answer,
                },
            })

        return faqs

    def _to_html_snippet(self, schema: dict) -> str:
        """Convert schema to an embeddable HTML script tag."""
        json_str = json.dumps(schema, indent=2)
        return f'<script type="application/ld+json">\n{json_str}\n</script>'

    def validate(self, json_ld: dict) -> dict:
        """Validate a JSON-LD schema and provide recommendations."""
        errors = []
        warnings = []
        recommendations = []

        # Check @context
        if "@context" not in json_ld:
            errors.append("Missing @context — required for valid JSON-LD")
        elif json_ld["@context"] != "https://schema.org":
            warnings.append("@context should be 'https://schema.org'")

        # Check @type
        if "@type" not in json_ld:
            errors.append("Missing @type — required to specify the schema type")

        schema_type = json_ld.get("@type", "")

        # Type-specific validations
        if schema_type == "LocalBusiness":
            if not json_ld.get("name"):
                errors.append("LocalBusiness: 'name' is required")
            if not json_ld.get("address"):
                warnings.append("LocalBusiness: 'address' is recommended for local AI visibility")
                recommendations.append("Add a complete address to improve local AI search citations")
            if not json_ld.get("telephone"):
                recommendations.append("Add a telephone number for better local business visibility")

        elif schema_type == "Product":
            if not json_ld.get("name"):
                errors.append("Product: 'name' is required")
            if not json_ld.get("offers"):
                warnings.append("Product: 'offers' with price is strongly recommended")
                recommendations.append("Add pricing information — AI engines frequently cite product prices")
            if not json_ld.get("aggregateRating"):
                recommendations.append("Add ratings/reviews to increase citation likelihood")

        elif schema_type == "FAQPage":
            entities = json_ld.get("mainEntity", [])
            if not entities:
                errors.append("FAQPage: needs at least one Question entity")
                recommendations.append("Add 3-5 frequently asked questions with detailed answers")
            elif len(entities) < 3:
                recommendations.append("Add more FAQ entries (5-10 is optimal for AI visibility)")

        elif schema_type == "Article":
            if not json_ld.get("headline"):
                errors.append("Article: 'headline' is required")
            if not json_ld.get("author"):
                recommendations.append("Add author information to boost E-E-A-T signals")
            if not json_ld.get("datePublished"):
                recommendations.append("Add publication date — AI engines prefer recent content")

        # Determine status
        if errors:
            status = "invalid"
        elif warnings:
            status = "valid_with_warnings"
        else:
            status = "valid"

        all_recommendations = [*[f"Error: {e}" for e in errors], *[f"Warning: {w}" for w in warnings], *recommendations]

        return {
            "status": status,
            "errors": errors,
            "warnings": warnings,
            "recommendations": all_recommendations,
        }
