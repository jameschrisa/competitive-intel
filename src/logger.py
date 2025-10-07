import logging
import os
from datetime import datetime
from typing import Optional

class MarketIntelLogger:
    """Centralized logging configuration for Market Intelligence system"""

    @staticmethod
    def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None,
                     enable_console: bool = True) -> logging.Logger:
        """
        Setup logging configuration

        Args:
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Optional log file path
            enable_console: Whether to enable console logging

        Returns:
            Configured logger instance
        """
        # Create logs directory if needed
        if log_file:
            log_dir = os.path.dirname(log_file)
            if log_dir:
                os.makedirs(log_dir, exist_ok=True)

        # Configure root logger
        logger = logging.getLogger()
        logger.setLevel(getattr(logging, log_level.upper()))

        # Clear existing handlers
        logger.handlers.clear()

        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # Console handler
        if enable_console:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(getattr(logging, log_level.upper()))
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        # File handler
        if log_file:
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(getattr(logging, log_level.upper()))
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        return logger

    @staticmethod
    def get_default_log_file() -> str:
        """Get default log file path"""
        timestamp = datetime.now().strftime("%Y%m%d")
        return f"logs/market_intel_{timestamp}.log"

    @staticmethod
    def log_job_start(logger: logging.Logger, job_name: str):
        """Log job start with standard format"""
        logger.info("=" * 60)
        logger.info(f"Starting job: {job_name}")
        logger.info(f"Timestamp: {datetime.now().isoformat()}")
        logger.info("=" * 60)

    @staticmethod
    def log_job_end(logger: logging.Logger, job_name: str, success: bool = True,
                   duration: Optional[float] = None):
        """Log job completion with standard format"""
        status = "COMPLETED" if success else "FAILED"
        logger.info("-" * 60)
        if duration:
            logger.info(f"Job {status}: {job_name} (Duration: {duration:.2f}s)")
        else:
            logger.info(f"Job {status}: {job_name}")
        logger.info(f"Timestamp: {datetime.now().isoformat()}")
        logger.info("-" * 60)

    @staticmethod
    def log_competitor_processing(logger: logging.Logger, competitor_name: str,
                                action: str, success: bool = True):
        """Log competitor-specific processing"""
        status = "✓" if success else "✗"
        logger.info(f"{status} {action}: {competitor_name}")

    @staticmethod
    def log_changes_detected(logger: logging.Logger, competitor_name: str,
                           changes: dict):
        """Log detected changes in a structured format"""
        if changes.get("has_changes"):
            logger.warning(f"🚨 CHANGES DETECTED for {competitor_name}")
            changed_elements = changes.get("changed_elements", [])
            logger.warning(f"Changed elements: {', '.join(changed_elements)}")

            for element in changed_elements:
                change_detail = changes.get("change_details", {}).get(element)
                if change_detail and "similarity_score" in change_detail:
                    similarity_percent = int(change_detail["similarity_score"] * 100)
                    logger.warning(f"  - {element}: {similarity_percent}% similarity")
        else:
            logger.info(f"✅ No significant changes detected for {competitor_name}")

    @staticmethod
    def log_error_with_context(logger: logging.Logger, error: Exception,
                             context: str, competitor_name: str = None):
        """Log errors with contextual information"""
        error_msg = f"Error in {context}"
        if competitor_name:
            error_msg += f" for {competitor_name}"
        error_msg += f": {str(error)}"

        logger.error(error_msg)
        logger.debug(f"Exception details: {type(error).__name__}: {error}", exc_info=True)

    @staticmethod
    def log_system_stats(logger: logging.Logger, stats: dict):
        """Log system statistics"""
        logger.info("System Statistics:")
        for key, value in stats.items():
            logger.info(f"  {key}: {value}")

def setup_default_logging() -> logging.Logger:
    """Setup default logging configuration"""
    log_file = MarketIntelLogger.get_default_log_file()
    return MarketIntelLogger.setup_logging(
        log_level="INFO",
        log_file=log_file,
        enable_console=True
    )