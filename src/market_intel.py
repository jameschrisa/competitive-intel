import time
import logging
from typing import Dict, List, Optional
from datetime import datetime

from .config import Config
from .scraper import WebScraper
from .analyzer import ContentAnalyzer
from .database import SnapshotDatabase
from .notion_client import NotionReporter
from .logger import MarketIntelLogger

class MarketIntelligence:
    """Main orchestrator for market intelligence automation"""

    def __init__(self, config_path: str = "config.yaml"):
        self.config = Config(config_path)
        self.logger = self._setup_logging()
        self._initialize_components()

    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        return MarketIntelLogger.setup_logging(
            log_level="INFO",
            log_file=MarketIntelLogger.get_default_log_file(),
            enable_console=True
        )

    def _initialize_components(self):
        """Initialize all system components"""
        try:
            # Initialize web scraper
            user_agent = self.config.get_user_agent()
            self.scraper = WebScraper(user_agent=user_agent)

            # Initialize content analyzer
            openai_api_key = self.config.get_openai_api_key()
            self.analyzer = ContentAnalyzer(api_key=openai_api_key)

            # Initialize database
            db_path = self.config.get_database_path()
            self.database = SnapshotDatabase(db_path)

            # Initialize Notion reporter
            notion_token = self.config.get_notion_token()
            notion_db_id = self.config.get_notion_database_id()
            self.notion = NotionReporter(token=notion_token, database_id=notion_db_id)

            self.logger.info("All components initialized successfully")

        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
            raise

    def run_analysis(self) -> Dict[str, bool]:
        """
        Run complete market intelligence analysis for all competitors

        Returns:
            Dictionary mapping competitor names to success status
        """
        start_time = time.time()
        MarketIntelLogger.log_job_start(self.logger, "Market Intelligence Analysis")

        results = {}
        competitors = self.config.get_competitors()

        if not competitors:
            self.logger.warning("No competitors configured")
            return results

        # Verify Notion access
        if not self.notion.create_database_if_needed():
            self.logger.error("Cannot access Notion database. Check configuration.")
            return results

        for competitor in competitors:
            competitor_name = competitor['name']
            MarketIntelLogger.log_competitor_processing(
                self.logger, competitor_name, "Starting analysis"
            )

            try:
                success = self._process_competitor(competitor)
                results[competitor_name] = success

                MarketIntelLogger.log_competitor_processing(
                    self.logger, competitor_name, "Analysis completed", success
                )

            except Exception as e:
                MarketIntelLogger.log_error_with_context(
                    self.logger, e, "competitor analysis", competitor_name
                )
                results[competitor_name] = False

        # Log summary
        successful = sum(1 for success in results.values() if success)
        total = len(results)
        self.logger.info(f"Analysis completed: {successful}/{total} competitors processed successfully")

        duration = time.time() - start_time
        MarketIntelLogger.log_job_end(self.logger, "Market Intelligence Analysis", True, duration)

        return results

    def _process_competitor(self, competitor: Dict) -> bool:
        """
        Process a single competitor

        Args:
            competitor: Competitor configuration

        Returns:
            True if processing was successful
        """
        competitor_name = competitor['name']
        url = competitor['url']
        selectors = competitor['selectors']

        # Step 1: Scrape website
        self.logger.info(f"Scraping {competitor_name} at {url}")
        scraped_data = self.scraper.scrape_website(url, selectors)

        if not scraped_data:
            self.logger.error(f"Failed to scrape {competitor_name}")
            return False

        # Step 2: Analyze content
        self.logger.info(f"Analyzing content for {competitor_name}")
        analysis = self.analyzer.analyze_marketing_content(scraped_data)

        if not analysis:
            self.logger.error(f"Failed to analyze content for {competitor_name}")
            return False

        # Step 3: Save snapshot
        snapshot_id = self.database.save_snapshot(
            competitor_name, url, scraped_data, analysis
        )

        # Step 4: Check for changes
        changes = self._detect_changes(competitor_name, analysis, snapshot_id)

        # Step 5: Log changes
        MarketIntelLogger.log_changes_detected(self.logger, competitor_name, changes)

        # Step 6: Post to Notion if changes detected or if it's the first run
        should_post = changes.get("has_changes", False) or self._is_first_run(competitor_name)

        if should_post:
            success = self.notion.post_changes(competitor_name, changes, analysis)
            if success:
                self.logger.info(f"Posted update to Notion for {competitor_name}")
            else:
                self.logger.warning(f"Failed to post to Notion for {competitor_name}")

        return True

    def _detect_changes(self, competitor_name: str, current_analysis: Dict,
                       current_snapshot_id: int) -> Dict:
        """
        Detect changes compared to previous snapshot

        Args:
            competitor_name: Name of competitor
            current_analysis: Current analysis results
            current_snapshot_id: ID of current snapshot

        Returns:
            Dictionary of detected changes
        """
        # Get previous snapshot
        previous_data = self.database.get_previous_snapshot(competitor_name, current_snapshot_id)

        if not previous_data:
            # No previous data, so no changes to detect
            return {"has_changes": False, "changed_elements": [], "change_details": {}}

        previous_snapshot_id, _, previous_analysis = previous_data

        # Compare analyses
        threshold = self.config.get_change_threshold()
        changes = self.analyzer.compare_analyses(current_analysis, previous_analysis, threshold)

        # Save change detection results
        if changes.get("has_changes"):
            summary = f"Changes detected in: {', '.join(changes.get('changed_elements', []))}"
            self.database.save_change_detection(
                competitor_name, previous_snapshot_id, current_snapshot_id, changes, summary
            )

        return changes

    def _is_first_run(self, competitor_name: str) -> bool:
        """Check if this is the first run for a competitor"""
        history = self.database.get_competitor_history(competitor_name, limit=2)
        return len(history) <= 1

    def get_system_status(self) -> Dict:
        """Get system status and statistics"""
        try:
            db_stats = self.database.get_database_stats()
            config_summary = self.config.get_config_summary()

            status = {
                "database": db_stats,
                "configuration": config_summary,
                "last_run": datetime.now().isoformat(),
                "components": {
                    "scraper": "✓ Initialized",
                    "analyzer": "✓ Initialized",
                    "database": "✓ Initialized",
                    "notion": "✓ Initialized"
                }
            }

            # Test API connections
            try:
                self.config.get_openai_api_key()
                status["components"]["openai_api"] = "✓ Configured"
            except ValueError:
                status["components"]["openai_api"] = "✗ Not configured"

            try:
                self.config.get_notion_token()
                self.config.get_notion_database_id()
                status["components"]["notion_api"] = "✓ Configured"
            except ValueError:
                status["components"]["notion_api"] = "✗ Not configured"

            return status

        except Exception as e:
            self.logger.error(f"Error getting system status: {e}")
            return {"error": str(e)}

    def cleanup_old_data(self, keep_per_competitor: int = 20):
        """Clean up old snapshots to save disk space"""
        self.logger.info(f"Cleaning up old snapshots (keeping {keep_per_competitor} per competitor)")
        self.database.cleanup_old_snapshots(keep_per_competitor)

    def get_change_history(self, competitor_name: str = None, limit: int = 10) -> List[Dict]:
        """Get change history"""
        return self.database.get_change_history(competitor_name, limit)

    def test_competitor_scraping(self, competitor_name: str) -> Dict:
        """
        Test scraping for a specific competitor without saving to database

        Args:
            competitor_name: Name of competitor to test

        Returns:
            Dictionary with test results
        """
        competitors = {comp['name']: comp for comp in self.config.get_competitors()}

        if competitor_name not in competitors:
            return {"error": f"Competitor '{competitor_name}' not found in configuration"}

        competitor = competitors[competitor_name]
        url = competitor['url']
        selectors = competitor['selectors']

        try:
            # Test scraping
            self.logger.info(f"Testing scraping for {competitor_name}")
            scraped_data = self.scraper.scrape_website(url, selectors)

            if not scraped_data:
                return {"error": "Failed to scrape website"}

            # Test analysis
            self.logger.info(f"Testing analysis for {competitor_name}")
            analysis = self.analyzer.analyze_marketing_content(scraped_data)

            return {
                "success": True,
                "competitor": competitor_name,
                "url": url,
                "scraped_data": scraped_data,
                "analysis": analysis
            }

        except Exception as e:
            self.logger.error(f"Test failed for {competitor_name}: {e}")
            return {"error": str(e)}

# Convenience function for scheduled jobs
def run_market_intelligence(config_path: str = "config.yaml") -> Dict[str, bool]:
    """
    Convenience function to run market intelligence analysis

    Args:
        config_path: Path to configuration file

    Returns:
        Dictionary mapping competitor names to success status
    """
    market_intel = MarketIntelligence(config_path)
    return market_intel.run_analysis()