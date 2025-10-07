from notion_client import Client
import logging
from typing import Dict, List, Optional
from datetime import datetime

class NotionReporter:
    def __init__(self, token: str, database_id: str):
        self.client = Client(auth=token)
        self.database_id = database_id

    def post_changes(self, competitor_name: str, changes: Dict, current_analysis: Dict) -> bool:
        """
        Post detected changes to Notion database

        Args:
            competitor_name: Name of the competitor
            changes: Dictionary of detected changes
            current_analysis: Current marketing analysis

        Returns:
            True if successful, False otherwise
        """
        try:
            # Create page properties
            properties = {
                "Competitor": {
                    "title": [
                        {
                            "text": {
                                "content": competitor_name
                            }
                        }
                    ]
                },
                "Date": {
                    "date": {
                        "start": datetime.now().isoformat()
                    }
                },
                "Changes Detected": {
                    "checkbox": changes.get("has_changes", False)
                },
                "Changed Elements": {
                    "multi_select": [
                        {"name": element} for element in changes.get("changed_elements", [])
                    ]
                },
                "Source URL": {
                    "url": current_analysis.get("source_url", "")
                }
            }

            # Create page content
            content = self._create_page_content(competitor_name, changes, current_analysis)

            # Create the page
            response = self.client.pages.create(
                parent={"database_id": self.database_id},
                properties=properties,
                children=content
            )

            logging.info(f"Successfully posted changes for {competitor_name} to Notion")
            return True

        except Exception as e:
            logging.error(f"Error posting to Notion for {competitor_name}: {e}")
            return False

    def _create_page_content(self, competitor_name: str, changes: Dict, current_analysis: Dict) -> List[Dict]:
        """Create rich content for the Notion page"""
        content = []

        # Header
        content.append({
            "object": "block",
            "type": "heading_1",
            "heading_1": {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {"content": f"Marketing Intelligence Report: {competitor_name}"}
                    }
                ]
            }
        })

        # Summary
        if changes.get("has_changes"):
            content.append({
                "object": "block",
                "type": "callout",
                "callout": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": "🚨 Significant changes detected in marketing messaging"}
                        }
                    ],
                    "icon": {"emoji": "⚠️"}
                }
            })

            # Changed elements
            content.append({
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": "Changed Elements"}
                        }
                    ]
                }
            })

            changed_elements_text = ", ".join(changes.get("changed_elements", []))
            content.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": changed_elements_text}
                        }
                    ]
                }
            })

            # Detailed changes
            for element, change_detail in changes.get("change_details", {}).items():
                content.extend(self._create_change_section(element, change_detail))

        else:
            content.append({
                "object": "block",
                "type": "callout",
                "callout": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": "✅ No significant changes detected since last check"}
                        }
                    ],
                    "icon": {"emoji": "✅"}
                }
            })

        # Current marketing analysis
        content.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {"content": "Current Marketing Analysis"}
                    }
                ]
            }
        })

        content.extend(self._create_current_analysis_section(current_analysis))

        return content

    def _create_change_section(self, element: str, change_detail: Dict) -> List[Dict]:
        """Create a section showing changes for a specific element"""
        content = []

        # Element header
        content.append({
            "object": "block",
            "type": "heading_3",
            "heading_3": {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {"content": f"🔄 {element.replace('_', ' ').title()}"}
                    }
                ]
            }
        })

        # Previous value
        if "previous" in change_detail:
            content.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": "Previous: "},
                            "annotations": {"bold": True}
                        },
                        {
                            "type": "text",
                            "text": {"content": str(change_detail["previous"])}
                        }
                    ]
                }
            })

        # Current value
        if "current" in change_detail:
            content.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": "Current: "},
                            "annotations": {"bold": True}
                        },
                        {
                            "type": "text",
                            "text": {"content": str(change_detail["current"])}
                        }
                    ]
                }
            })

        # Similarity score
        if "similarity_score" in change_detail:
            similarity_percent = int(change_detail["similarity_score"] * 100)
            content.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": f"Similarity: {similarity_percent}%"},
                            "annotations": {"italic": True}
                        }
                    ]
                }
            })

        return content

    def _create_current_analysis_section(self, analysis: Dict) -> List[Dict]:
        """Create section showing current marketing analysis"""
        content = []

        # Core benefit claims
        if analysis.get("core_benefit_claims"):
            content.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": "💡 Core Benefits: "},
                            "annotations": {"bold": True}
                        },
                        {
                            "type": "text",
                            "text": {"content": " | ".join(analysis["core_benefit_claims"])}
                        }
                    ]
                }
            })

        # Primary headline
        headlines = analysis.get("headlines", {})
        if headlines.get("primary_headline"):
            content.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": "📢 Primary Headline: "},
                            "annotations": {"bold": True}
                        },
                        {
                            "type": "text",
                            "text": {"content": headlines["primary_headline"]}
                        }
                    ]
                }
            })

        # Positioning
        if analysis.get("positioning"):
            content.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": "🎯 Positioning: "},
                            "annotations": {"bold": True}
                        },
                        {
                            "type": "text",
                            "text": {"content": analysis["positioning"]}
                        }
                    ]
                }
            })

        # Pricing
        pricing = analysis.get("pricing_structure", {})
        if pricing.get("pricing_model") or pricing.get("price_points"):
            pricing_text = pricing.get("pricing_model", "")
            if pricing.get("price_points"):
                pricing_text += f" | Prices: {', '.join(pricing['price_points'])}"

            content.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {"content": "💰 Pricing: "},
                            "annotations": {"bold": True}
                        },
                        {
                            "type": "text",
                            "text": {"content": pricing_text}
                        }
                    ]
                }
            })

        return content

    def create_database_if_needed(self) -> bool:
        """
        Check if database exists and create it if it doesn't
        Note: This requires the Notion integration to have access to the parent page
        """
        try:
            # Try to retrieve the database to check if it exists
            self.client.databases.retrieve(database_id=self.database_id)
            return True
        except Exception:
            logging.warning("Could not access database. Make sure the database ID is correct and the integration has access.")
            return False