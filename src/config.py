import yaml
import os
from typing import Dict, List, Optional
from dotenv import load_dotenv
import logging

class Config:
    """Configuration manager for Market Intelligence system"""

    def __init__(self, config_path: str = "config.yaml", env_path: str = ".env"):
        self.config_path = config_path
        self.env_path = env_path
        self._config = {}
        self._load_config()

    def _load_config(self):
        """Load configuration from YAML file and environment variables"""
        # Load environment variables
        if os.path.exists(self.env_path):
            load_dotenv(self.env_path)

        # Load YAML configuration
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as file:
                self._config = yaml.safe_load(file) or {}
        else:
            logging.warning(f"Config file {self.config_path} not found. Using defaults.")
            self._config = self._get_default_config()

        # Validate configuration
        self._validate_config()

    def _get_default_config(self) -> Dict:
        """Get default configuration if no config file exists"""
        return {
            "competitors": [],
            "schedule": {
                "day": 1,
                "hour": 9,
                "minute": 0
            },
            "analysis": {
                "change_threshold": 0.15,
                "track_elements": ["hero_headline", "main_benefits", "pricing", "key_features"]
            },
            "database": {
                "path": "data/snapshots.db"
            }
        }

    def _validate_config(self):
        """Validate configuration values"""
        # Validate competitors
        competitors = self.get_competitors()
        if not competitors:
            logging.warning("No competitors configured")

        for competitor in competitors:
            if not all(key in competitor for key in ['name', 'url', 'selectors']):
                raise ValueError(f"Invalid competitor configuration: {competitor}")

        # Validate schedule
        schedule = self.get_schedule_config()
        day = schedule.get('day', 1)
        hour = schedule.get('hour', 9)
        minute = schedule.get('minute', 0)

        if not (1 <= day <= 31):
            raise ValueError(f"Invalid schedule day: {day}. Must be between 1 and 31.")
        if not (0 <= hour <= 23):
            raise ValueError(f"Invalid schedule hour: {hour}. Must be between 0 and 23.")
        if not (0 <= minute <= 59):
            raise ValueError(f"Invalid schedule minute: {minute}. Must be between 0 and 59.")

        # Validate change threshold
        threshold = self.get_change_threshold()
        if not (0.0 <= threshold <= 1.0):
            raise ValueError(f"Invalid change threshold: {threshold}. Must be between 0.0 and 1.0.")

    def get_competitors(self) -> List[Dict]:
        """Get list of competitor configurations"""
        return self._config.get('competitors', [])

    def get_schedule_config(self) -> Dict:
        """Get schedule configuration"""
        return self._config.get('schedule', {})

    def get_analysis_config(self) -> Dict:
        """Get analysis configuration"""
        return self._config.get('analysis', {})

    def get_database_config(self) -> Dict:
        """Get database configuration"""
        return self._config.get('database', {})

    def get_change_threshold(self) -> float:
        """Get change detection threshold"""
        return self.get_analysis_config().get('change_threshold', 0.15)

    def get_tracked_elements(self) -> List[str]:
        """Get list of elements to track for changes"""
        return self.get_analysis_config().get('track_elements', [
            'hero_headline', 'main_benefits', 'pricing', 'key_features'
        ])

    def get_database_path(self) -> str:
        """Get database file path"""
        return self.get_database_config().get('path', 'data/snapshots.db')

    def get_openai_api_key(self) -> str:
        """Get OpenAI API key from environment"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        return api_key

    def get_notion_token(self) -> str:
        """Get Notion integration token from environment"""
        token = os.getenv('NOTION_TOKEN')
        if not token:
            raise ValueError("NOTION_TOKEN environment variable not set")
        return token

    def get_notion_database_id(self) -> str:
        """Get Notion database ID from environment"""
        database_id = os.getenv('NOTION_DATABASE_ID')
        if not database_id:
            raise ValueError("NOTION_DATABASE_ID environment variable not set")
        return database_id

    def get_user_agent(self) -> str:
        """Get user agent string for web scraping"""
        return os.getenv('USER_AGENT', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

    def add_competitor(self, name: str, url: str, selectors: Dict[str, str]) -> bool:
        """
        Add a new competitor to the configuration

        Args:
            name: Competitor name
            url: Website URL
            selectors: CSS selectors for content extraction

        Returns:
            True if added successfully
        """
        competitor = {
            'name': name,
            'url': url,
            'selectors': selectors
        }

        # Check if competitor already exists
        existing_names = [comp['name'] for comp in self.get_competitors()]
        if name in existing_names:
            logging.warning(f"Competitor '{name}' already exists")
            return False

        self._config.setdefault('competitors', []).append(competitor)
        return self.save_config()

    def remove_competitor(self, name: str) -> bool:
        """
        Remove a competitor from the configuration

        Args:
            name: Competitor name to remove

        Returns:
            True if removed successfully
        """
        competitors = self.get_competitors()
        updated_competitors = [comp for comp in competitors if comp['name'] != name]

        if len(updated_competitors) == len(competitors):
            logging.warning(f"Competitor '{name}' not found")
            return False

        self._config['competitors'] = updated_competitors
        return self.save_config()

    def update_schedule(self, day: int = None, hour: int = None, minute: int = None) -> bool:
        """
        Update schedule configuration

        Args:
            day: Day of month (1-31)
            hour: Hour (0-23)
            minute: Minute (0-59)

        Returns:
            True if updated successfully
        """
        schedule = self._config.setdefault('schedule', {})

        if day is not None:
            if not (1 <= day <= 31):
                raise ValueError(f"Invalid day: {day}. Must be between 1 and 31.")
            schedule['day'] = day

        if hour is not None:
            if not (0 <= hour <= 23):
                raise ValueError(f"Invalid hour: {hour}. Must be between 0 and 23.")
            schedule['hour'] = hour

        if minute is not None:
            if not (0 <= minute <= 59):
                raise ValueError(f"Invalid minute: {minute}. Must be between 0 and 59.")
            schedule['minute'] = minute

        return self.save_config()

    def update_change_threshold(self, threshold: float) -> bool:
        """
        Update change detection threshold

        Args:
            threshold: New threshold value (0.0 - 1.0)

        Returns:
            True if updated successfully
        """
        if not (0.0 <= threshold <= 1.0):
            raise ValueError(f"Invalid threshold: {threshold}. Must be between 0.0 and 1.0.")

        analysis_config = self._config.setdefault('analysis', {})
        analysis_config['change_threshold'] = threshold
        return self.save_config()

    def save_config(self) -> bool:
        """
        Save current configuration to file

        Returns:
            True if saved successfully
        """
        try:
            with open(self.config_path, 'w') as file:
                yaml.dump(self._config, file, default_flow_style=False, indent=2)
            logging.info(f"Configuration saved to {self.config_path}")
            return True
        except Exception as e:
            logging.error(f"Failed to save configuration: {e}")
            return False

    def reload_config(self):
        """Reload configuration from file"""
        self._load_config()
        logging.info("Configuration reloaded")

    def get_config_summary(self) -> Dict:
        """Get a summary of current configuration"""
        return {
            "competitors_count": len(self.get_competitors()),
            "schedule": self.get_schedule_config(),
            "change_threshold": self.get_change_threshold(),
            "tracked_elements": self.get_tracked_elements(),
            "database_path": self.get_database_path()
        }