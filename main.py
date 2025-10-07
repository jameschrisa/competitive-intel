#!/usr/bin/env python3
"""
Market Intelligence Automation - Main Entry Point

This script provides various modes for running the market intelligence system:
- Run analysis once
- Start scheduled automation
- Test competitor scraping
- View system status
"""

import argparse
import sys
import time
from src.market_intel import MarketIntelligence, run_market_intelligence
from src.scheduler import MarketIntelScheduler, SchedulerConfig
from src.logger import setup_default_logging

def run_once(config_path: str = "config.yaml") -> int:
    """Run analysis once and exit"""
    logger = setup_default_logging()
    logger.info("Running market intelligence analysis once...")

    try:
        results = run_market_intelligence(config_path)

        successful = sum(1 for success in results.values() if success)
        total = len(results)

        if successful == total and total > 0:
            logger.info(f"✅ All {total} competitors processed successfully")
            return 0
        elif successful > 0:
            logger.warning(f"⚠️  {successful}/{total} competitors processed successfully")
            return 1
        else:
            logger.error("❌ No competitors processed successfully")
            return 2

    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        return 3

def start_scheduler(config_path: str = "config.yaml", test_mode: bool = False) -> int:
    """Start the scheduled automation"""
    logger = setup_default_logging()

    try:
        # Load configuration
        market_intel = MarketIntelligence(config_path)
        schedule_config = SchedulerConfig.from_config(market_intel.config._config)

        # Validate schedule
        if not SchedulerConfig.validate_schedule_config(
            schedule_config['day'],
            schedule_config['hour'],
            schedule_config['minute']
        ):
            return 1

        # Create scheduler
        scheduler = MarketIntelScheduler()

        if test_mode:
            logger.info("Starting in test mode - will run every 2 minutes")
            scheduler.add_test_job(
                job_func=run_market_intelligence,
                seconds=120,  # Run every 2 minutes for testing
                config_path=config_path
            )
        else:
            logger.info(f"Scheduling monthly job for day {schedule_config['day']} at {schedule_config['hour']:02d}:{schedule_config['minute']:02d}")
            scheduler.add_monthly_job(
                job_func=run_market_intelligence,
                day=schedule_config['day'],
                hour=schedule_config['hour'],
                minute=schedule_config['minute'],
                config_path=config_path
            )

        # Start scheduler
        scheduler.start()
        return 0

    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")
        return 0
    except Exception as e:
        logger.error(f"Scheduler failed: {e}")
        return 1

def test_competitor(competitor_name: str, config_path: str = "config.yaml") -> int:
    """Test scraping for a specific competitor"""
    logger = setup_default_logging()

    try:
        market_intel = MarketIntelligence(config_path)
        result = market_intel.test_competitor_scraping(competitor_name)

        if result.get("success"):
            logger.info(f"✅ Test successful for {competitor_name}")
            logger.info(f"Scraped {len(result['scraped_data'])} data fields")
            logger.info(f"Analysis extracted: {list(result['analysis'].keys())}")
            return 0
        else:
            logger.error(f"❌ Test failed for {competitor_name}: {result.get('error')}")
            return 1

    except Exception as e:
        logger.error(f"Test failed: {e}")
        return 1

def show_status(config_path: str = "config.yaml") -> int:
    """Show system status"""
    logger = setup_default_logging()

    try:
        market_intel = MarketIntelligence(config_path)
        status = market_intel.get_system_status()

        if "error" in status:
            logger.error(f"Status check failed: {status['error']}")
            return 1

        logger.info("=== Market Intelligence System Status ===")
        logger.info(f"Last run: {status.get('last_run', 'Never')}")

        # Configuration
        config = status.get('configuration', {})
        logger.info(f"Competitors configured: {config.get('competitors_count', 0)}")
        logger.info(f"Change threshold: {config.get('change_threshold', 'N/A')}")
        logger.info(f"Schedule: Day {config.get('schedule', {}).get('day')} at {config.get('schedule', {}).get('hour', 0):02d}:{config.get('schedule', {}).get('minute', 0):02d}")

        # Database
        db = status.get('database', {})
        logger.info(f"Total snapshots: {db.get('total_snapshots', 0)}")
        logger.info(f"Change records: {db.get('total_change_records', 0)}")
        logger.info(f"Database size: {db.get('database_size_mb', 0)} MB")

        # Components
        components = status.get('components', {})
        logger.info("Component status:")
        for component, status_msg in components.items():
            logger.info(f"  {component}: {status_msg}")

        return 0

    except Exception as e:
        logger.error(f"Status check failed: {e}")
        return 1

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Market Intelligence Automation System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py run                    # Run analysis once
  python main.py schedule               # Start monthly scheduler
  python main.py schedule --test        # Start test scheduler (every 2 min)
  python main.py test "Competitor A"    # Test scraping for one competitor
  python main.py status                 # Show system status
        """
    )

    parser.add_argument(
        'command',
        choices=['run', 'schedule', 'test', 'status'],
        help='Command to execute'
    )

    parser.add_argument(
        'competitor',
        nargs='?',
        help='Competitor name (required for test command)'
    )

    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )

    parser.add_argument(
        '--test',
        action='store_true',
        help='Run scheduler in test mode (every 2 minutes)'
    )

    args = parser.parse_args()

    # Route commands
    if args.command == 'run':
        return run_once(args.config)

    elif args.command == 'schedule':
        return start_scheduler(args.config, args.test)

    elif args.command == 'test':
        if not args.competitor:
            print("Error: competitor name required for test command")
            print("Usage: python main.py test 'Competitor Name'")
            return 1
        return test_competitor(args.competitor, args.config)

    elif args.command == 'status':
        return show_status(args.config)

    else:
        parser.print_help()
        return 1

if __name__ == "__main__":
    sys.exit(main())