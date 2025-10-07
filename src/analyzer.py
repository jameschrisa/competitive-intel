import openai
import json
import logging
from typing import Dict, List, Optional, Tuple
from difflib import SequenceMatcher

class ContentAnalyzer:
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)

    def analyze_marketing_content(self, scraped_data: Dict[str, str]) -> Dict[str, any]:
        """
        Use AI to analyze scraped content and extract structured marketing intelligence

        Args:
            scraped_data: Raw scraped content from website

        Returns:
            Structured analysis with marketing elements
        """
        content_text = self._prepare_content_for_analysis(scraped_data)

        prompt = """
        Analyze the following website content and extract key marketing elements.
        Return a JSON response with the following structure:

        {
            "core_benefit_claims": ["list of main value propositions"],
            "key_features": ["list of product/service features"],
            "pricing_structure": {
                "pricing_model": "description of pricing approach",
                "price_points": ["list of specific prices if mentioned"],
                "tiers": ["list of pricing tiers if applicable"]
            },
            "headlines": {
                "primary_headline": "main hero headline",
                "secondary_headlines": ["other important headlines"]
            },
            "positioning": "brief description of how they position themselves",
            "target_audience": "apparent target customer segment",
            "competitive_angle": "what makes them different/unique"
        }

        Website content:
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a marketing intelligence analyst. Extract key marketing elements from website content and return structured JSON."},
                    {"role": "user", "content": f"{prompt}\n\n{content_text}"}
                ],
                temperature=0.3,
                max_tokens=1000
            )

            analysis_text = response.choices[0].message.content

            # Try to parse JSON from the response
            try:
                analysis = json.loads(analysis_text)
            except json.JSONDecodeError:
                # If direct JSON parsing fails, try to extract JSON from response
                analysis = self._extract_json_from_text(analysis_text)

            # Add metadata
            analysis['analyzed_at'] = scraped_data.get('scraped_at')
            analysis['source_url'] = scraped_data.get('url')

            return analysis

        except Exception as e:
            logging.error(f"Error analyzing content: {e}")
            return self._fallback_analysis(scraped_data)

    def _prepare_content_for_analysis(self, scraped_data: Dict[str, str]) -> str:
        """Prepare scraped content for AI analysis"""
        content_parts = []

        # Prioritize important elements
        priority_fields = ['page_title', 'meta_description', 'hero_headline', 'main_benefits']

        for field in priority_fields:
            if field in scraped_data and scraped_data[field]:
                content_parts.append(f"{field.upper()}: {scraped_data[field]}")

        # Add other fields
        for key, value in scraped_data.items():
            if key not in priority_fields and key not in ['scraped_at', 'url'] and value:
                content_parts.append(f"{key.upper()}: {value}")

        return "\n\n".join(content_parts)

    def _extract_json_from_text(self, text: str) -> Dict:
        """Extract JSON from text response that might contain other content"""
        try:
            # Find JSON-like content between braces
            start = text.find('{')
            end = text.rfind('}') + 1
            if start != -1 and end != 0:
                json_text = text[start:end]
                return json.loads(json_text)
        except:
            pass

        return self._create_fallback_structure()

    def _fallback_analysis(self, scraped_data: Dict[str, str]) -> Dict:
        """Create a basic analysis structure when AI analysis fails"""
        logging.warning("Using fallback analysis due to AI processing error")

        analysis = self._create_fallback_structure()

        # Try to extract some basic information
        if 'hero_headline' in scraped_data:
            analysis['headlines']['primary_headline'] = scraped_data['hero_headline']
        if 'page_title' in scraped_data:
            analysis['headlines']['secondary_headlines'] = [scraped_data['page_title']]
        if 'main_benefits' in scraped_data:
            analysis['core_benefit_claims'] = [scraped_data['main_benefits']]

        analysis['analyzed_at'] = scraped_data.get('scraped_at')
        analysis['source_url'] = scraped_data.get('url')

        return analysis

    def _create_fallback_structure(self) -> Dict:
        """Create empty analysis structure"""
        return {
            "core_benefit_claims": [],
            "key_features": [],
            "pricing_structure": {
                "pricing_model": "",
                "price_points": [],
                "tiers": []
            },
            "headlines": {
                "primary_headline": "",
                "secondary_headlines": []
            },
            "positioning": "",
            "target_audience": "",
            "competitive_angle": ""
        }

    def compare_analyses(self, current: Dict, previous: Dict, threshold: float = 0.15) -> Dict:
        """
        Compare two marketing analyses and identify significant changes

        Args:
            current: Current analysis
            previous: Previous analysis
            threshold: Similarity threshold (0.15 = report if less than 85% similar)

        Returns:
            Dictionary of detected changes
        """
        changes = {
            "has_changes": False,
            "changed_elements": [],
            "change_details": {}
        }

        # Compare key elements
        comparison_fields = [
            "core_benefit_claims",
            "key_features",
            "positioning",
            "target_audience",
            "competitive_angle"
        ]

        for field in comparison_fields:
            current_value = current.get(field, "")
            previous_value = previous.get(field, "")

            similarity = self._calculate_similarity(current_value, previous_value)

            if similarity < (1 - threshold):
                changes["has_changes"] = True
                changes["changed_elements"].append(field)
                changes["change_details"][field] = {
                    "previous": previous_value,
                    "current": current_value,
                    "similarity_score": similarity
                }

        # Compare headlines
        current_headline = current.get("headlines", {}).get("primary_headline", "")
        previous_headline = previous.get("headlines", {}).get("primary_headline", "")

        headline_similarity = self._calculate_similarity(current_headline, previous_headline)
        if headline_similarity < (1 - threshold):
            changes["has_changes"] = True
            changes["changed_elements"].append("primary_headline")
            changes["change_details"]["primary_headline"] = {
                "previous": previous_headline,
                "current": current_headline,
                "similarity_score": headline_similarity
            }

        # Compare pricing structure
        pricing_changes = self._compare_pricing(
            current.get("pricing_structure", {}),
            previous.get("pricing_structure", {})
        )

        if pricing_changes["has_changes"]:
            changes["has_changes"] = True
            changes["changed_elements"].append("pricing_structure")
            changes["change_details"]["pricing_structure"] = pricing_changes

        return changes

    def _calculate_similarity(self, text1: any, text2: any) -> float:
        """Calculate similarity between two pieces of text"""
        # Handle different data types
        str1 = str(text1) if text1 else ""
        str2 = str(text2) if text2 else ""

        if not str1 and not str2:
            return 1.0
        if not str1 or not str2:
            return 0.0

        return SequenceMatcher(None, str1.lower(), str2.lower()).ratio()

    def _compare_pricing(self, current_pricing: Dict, previous_pricing: Dict) -> Dict:
        """Compare pricing structures"""
        pricing_changes = {
            "has_changes": False,
            "changes": {}
        }

        # Compare pricing model
        if current_pricing.get("pricing_model") != previous_pricing.get("pricing_model"):
            pricing_changes["has_changes"] = True
            pricing_changes["changes"]["pricing_model"] = {
                "previous": previous_pricing.get("pricing_model"),
                "current": current_pricing.get("pricing_model")
            }

        # Compare price points
        current_prices = set(current_pricing.get("price_points", []))
        previous_prices = set(previous_pricing.get("price_points", []))

        if current_prices != previous_prices:
            pricing_changes["has_changes"] = True
            pricing_changes["changes"]["price_points"] = {
                "added": list(current_prices - previous_prices),
                "removed": list(previous_prices - current_prices)
            }

        return pricing_changes