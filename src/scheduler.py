from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import logging
import signal
import sys
from typing import Dict, List, Callable

class MarketIntelScheduler:
    def __init__(self):
        self.scheduler = BlockingScheduler()
        self.setup_signal_handlers()

    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            logging.info("Received shutdown signal, stopping scheduler...")
            self.scheduler.shutdown()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    def add_monthly_job(self, job_func: Callable, day: int = 1, hour: int = 9, minute: int = 0,
                       job_id: str = "monthly_market_intel", **kwargs):
        """
        Add a monthly scheduled job

        Args:
            job_func: Function to execute
            day: Day of month to run (1-31)
            hour: Hour to run (0-23)
            minute: Minute to run (0-59)
            job_id: Unique job identifier
            **kwargs: Additional arguments to pass to the job function
        """
        trigger = CronTrigger(
            day=day,
            hour=hour,
            minute=minute
        )

        self.scheduler.add_job(
            func=job_func,
            trigger=trigger,
            id=job_id,
            kwargs=kwargs,
            replace_existing=True
        )

        logging.info(f"Scheduled monthly job '{job_id}' for day {day} at {hour:02d}:{minute:02d}")

    def add_test_job(self, job_func: Callable, seconds: int = 60, job_id: str = "test_job", **kwargs):
        """
        Add a test job that runs every few seconds/minutes for testing

        Args:
            job_func: Function to execute
            seconds: Interval in seconds
            job_id: Unique job identifier
            **kwargs: Additional arguments to pass to the job function
        """
        self.scheduler.add_job(
            func=job_func,
            trigger='interval',
            seconds=seconds,
            id=job_id,
            kwargs=kwargs,
            replace_existing=True
        )

        logging.info(f"Scheduled test job '{job_id}' to run every {seconds} seconds")

    def run_once(self, job_func: Callable, **kwargs):
        """
        Run a job immediately (one-time execution)

        Args:
            job_func: Function to execute
            **kwargs: Additional arguments to pass to the job function
        """
        logging.info("Running job immediately...")
        try:
            job_func(**kwargs)
            logging.info("Job completed successfully")
        except Exception as e:
            logging.error(f"Job failed: {e}")
            raise

    def start(self):
        """Start the scheduler"""
        logging.info("Starting Market Intelligence scheduler...")
        logging.info("Scheduled jobs:")
        for job in self.scheduler.get_jobs():
            logging.info(f"  - {job.id}: {job.trigger}")

        try:
            self.scheduler.start()
        except KeyboardInterrupt:
            logging.info("Scheduler interrupted by user")
        except Exception as e:
            logging.error(f"Scheduler error: {e}")
            raise

    def stop(self):
        """Stop the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logging.info("Scheduler stopped")

    def list_jobs(self):
        """List all scheduled jobs"""
        jobs = self.scheduler.get_jobs()
        if not jobs:
            logging.info("No jobs scheduled")
            return

        logging.info("Scheduled jobs:")
        for job in jobs:
            next_run = job.next_run_time.strftime("%Y-%m-%d %H:%M:%S") if job.next_run_time else "Not scheduled"
            logging.info(f"  - {job.id}: {job.trigger} | Next run: {next_run}")

    def remove_job(self, job_id: str):
        """Remove a scheduled job"""
        try:
            self.scheduler.remove_job(job_id)
            logging.info(f"Removed job '{job_id}'")
        except Exception as e:
            logging.error(f"Failed to remove job '{job_id}': {e}")


class SchedulerConfig:
    """Configuration helper for scheduler settings"""

    @staticmethod
    def from_config(config: Dict) -> Dict:
        """
        Extract scheduler configuration from config dictionary

        Args:
            config: Configuration dictionary

        Returns:
            Scheduler parameters
        """
        schedule_config = config.get('schedule', {})

        return {
            'day': schedule_config.get('day', 1),
            'hour': schedule_config.get('hour', 9),
            'minute': schedule_config.get('minute', 0)
        }

    @staticmethod
    def validate_schedule_config(day: int, hour: int, minute: int) -> bool:
        """
        Validate schedule configuration

        Args:
            day: Day of month (1-31)
            hour: Hour (0-23)
            minute: Minute (0-59)

        Returns:
            True if valid, False otherwise
        """
        if not (1 <= day <= 31):
            logging.error(f"Invalid day: {day}. Must be between 1 and 31.")
            return False

        if not (0 <= hour <= 23):
            logging.error(f"Invalid hour: {hour}. Must be between 0 and 23.")
            return False

        if not (0 <= minute <= 59):
            logging.error(f"Invalid minute: {minute}. Must be between 0 and 59.")
            return False

        return True