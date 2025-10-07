import sqlite3
import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import os

class SnapshotDatabase:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._ensure_db_directory()
        self._init_database()

    def _ensure_db_directory(self):
        """Ensure the database directory exists"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)

    def _init_database(self):
        """Initialize the database schema"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    competitor_name TEXT NOT NULL,
                    url TEXT NOT NULL,
                    scraped_data TEXT NOT NULL,
                    analysis_data TEXT NOT NULL,
                    scraped_at TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS change_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    competitor_name TEXT NOT NULL,
                    previous_snapshot_id INTEGER,
                    current_snapshot_id INTEGER,
                    changes_detected TEXT NOT NULL,
                    change_summary TEXT,
                    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (previous_snapshot_id) REFERENCES snapshots (id),
                    FOREIGN KEY (current_snapshot_id) REFERENCES snapshots (id)
                )
            """)

            # Create indexes for better performance
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_snapshots_competitor_time
                ON snapshots (competitor_name, scraped_at DESC)
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_change_history_competitor
                ON change_history (competitor_name, detected_at DESC)
            """)

            conn.commit()

    def save_snapshot(self, competitor_name: str, url: str, scraped_data: Dict, analysis_data: Dict) -> int:
        """
        Save a new snapshot to the database

        Args:
            competitor_name: Name of the competitor
            url: Website URL
            scraped_data: Raw scraped content
            analysis_data: AI analysis results

        Returns:
            The ID of the created snapshot
        """
        scraped_at = datetime.fromtimestamp(scraped_data.get('scraped_at', datetime.now().timestamp()))

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                INSERT INTO snapshots (competitor_name, url, scraped_data, analysis_data, scraped_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                competitor_name,
                url,
                json.dumps(scraped_data),
                json.dumps(analysis_data),
                scraped_at
            ))

            snapshot_id = cursor.lastrowid
            conn.commit()

            logging.info(f"Saved snapshot {snapshot_id} for {competitor_name}")
            return snapshot_id

    def get_latest_snapshot(self, competitor_name: str) -> Optional[Tuple[int, Dict, Dict]]:
        """
        Get the most recent snapshot for a competitor

        Args:
            competitor_name: Name of the competitor

        Returns:
            Tuple of (snapshot_id, scraped_data, analysis_data) or None if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT id, scraped_data, analysis_data
                FROM snapshots
                WHERE competitor_name = ?
                ORDER BY scraped_at DESC
                LIMIT 1
            """, (competitor_name,))

            row = cursor.fetchone()
            if row:
                snapshot_id, scraped_data_json, analysis_data_json = row
                return (
                    snapshot_id,
                    json.loads(scraped_data_json),
                    json.loads(analysis_data_json)
                )

            return None

    def get_previous_snapshot(self, competitor_name: str, before_id: int) -> Optional[Tuple[int, Dict, Dict]]:
        """
        Get the snapshot before a specific snapshot ID for a competitor

        Args:
            competitor_name: Name of the competitor
            before_id: Snapshot ID to look before

        Returns:
            Tuple of (snapshot_id, scraped_data, analysis_data) or None if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT id, scraped_data, analysis_data
                FROM snapshots
                WHERE competitor_name = ? AND id < ?
                ORDER BY scraped_at DESC
                LIMIT 1
            """, (competitor_name, before_id))

            row = cursor.fetchone()
            if row:
                snapshot_id, scraped_data_json, analysis_data_json = row
                return (
                    snapshot_id,
                    json.loads(scraped_data_json),
                    json.loads(analysis_data_json)
                )

            return None

    def save_change_detection(self, competitor_name: str, previous_snapshot_id: int,
                            current_snapshot_id: int, changes: Dict, summary: str = None) -> int:
        """
        Save change detection results

        Args:
            competitor_name: Name of the competitor
            previous_snapshot_id: ID of the previous snapshot
            current_snapshot_id: ID of the current snapshot
            changes: Detected changes
            summary: Optional summary of changes

        Returns:
            The ID of the created change record
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                INSERT INTO change_history (competitor_name, previous_snapshot_id, current_snapshot_id,
                                          changes_detected, change_summary)
                VALUES (?, ?, ?, ?, ?)
            """, (
                competitor_name,
                previous_snapshot_id,
                current_snapshot_id,
                json.dumps(changes),
                summary
            ))

            change_id = cursor.lastrowid
            conn.commit()

            logging.info(f"Saved change detection {change_id} for {competitor_name}")
            return change_id

    def get_competitor_history(self, competitor_name: str, limit: int = 10) -> List[Dict]:
        """
        Get snapshot history for a competitor

        Args:
            competitor_name: Name of the competitor
            limit: Maximum number of snapshots to return

        Returns:
            List of snapshot records
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT id, url, scraped_at, created_at
                FROM snapshots
                WHERE competitor_name = ?
                ORDER BY scraped_at DESC
                LIMIT ?
            """, (competitor_name, limit))

            rows = cursor.fetchall()
            return [
                {
                    "id": row[0],
                    "url": row[1],
                    "scraped_at": row[2],
                    "created_at": row[3]
                }
                for row in rows
            ]

    def get_change_history(self, competitor_name: str = None, limit: int = 10) -> List[Dict]:
        """
        Get change detection history

        Args:
            competitor_name: Optional competitor filter
            limit: Maximum number of records to return

        Returns:
            List of change records
        """
        with sqlite3.connect(self.db_path) as conn:
            if competitor_name:
                cursor = conn.execute("""
                    SELECT id, competitor_name, previous_snapshot_id, current_snapshot_id,
                           changes_detected, change_summary, detected_at
                    FROM change_history
                    WHERE competitor_name = ?
                    ORDER BY detected_at DESC
                    LIMIT ?
                """, (competitor_name, limit))
            else:
                cursor = conn.execute("""
                    SELECT id, competitor_name, previous_snapshot_id, current_snapshot_id,
                           changes_detected, change_summary, detected_at
                    FROM change_history
                    ORDER BY detected_at DESC
                    LIMIT ?
                """, (limit,))

            rows = cursor.fetchall()
            return [
                {
                    "id": row[0],
                    "competitor_name": row[1],
                    "previous_snapshot_id": row[2],
                    "current_snapshot_id": row[3],
                    "changes_detected": json.loads(row[4]),
                    "change_summary": row[5],
                    "detected_at": row[6]
                }
                for row in rows
            ]

    def cleanup_old_snapshots(self, keep_per_competitor: int = 20):
        """
        Clean up old snapshots, keeping only the most recent ones per competitor

        Args:
            keep_per_competitor: Number of snapshots to keep per competitor
        """
        with sqlite3.connect(self.db_path) as conn:
            # Get all competitors
            cursor = conn.execute("SELECT DISTINCT competitor_name FROM snapshots")
            competitors = [row[0] for row in cursor.fetchall()]

            total_deleted = 0

            for competitor in competitors:
                # Get snapshot IDs to keep
                cursor = conn.execute("""
                    SELECT id FROM snapshots
                    WHERE competitor_name = ?
                    ORDER BY scraped_at DESC
                    LIMIT ?
                """, (competitor, keep_per_competitor))

                keep_ids = [str(row[0]) for row in cursor.fetchall()]

                if keep_ids:
                    # Delete old snapshots
                    placeholders = ','.join(['?'] * len(keep_ids))
                    cursor = conn.execute(f"""
                        DELETE FROM snapshots
                        WHERE competitor_name = ? AND id NOT IN ({placeholders})
                    """, [competitor] + keep_ids)

                    deleted_count = cursor.rowcount
                    total_deleted += deleted_count

                    if deleted_count > 0:
                        logging.info(f"Deleted {deleted_count} old snapshots for {competitor}")

            conn.commit()
            logging.info(f"Cleanup completed. Total snapshots deleted: {total_deleted}")

    def get_database_stats(self) -> Dict:
        """Get database statistics"""
        with sqlite3.connect(self.db_path) as conn:
            # Count snapshots per competitor
            cursor = conn.execute("""
                SELECT competitor_name, COUNT(*) as snapshot_count
                FROM snapshots
                GROUP BY competitor_name
            """)
            competitor_stats = {row[0]: row[1] for row in cursor.fetchall()}

            # Total counts
            cursor = conn.execute("SELECT COUNT(*) FROM snapshots")
            total_snapshots = cursor.fetchone()[0]

            cursor = conn.execute("SELECT COUNT(*) FROM change_history")
            total_changes = cursor.fetchone()[0]

            # Database size
            db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0

            return {
                "total_snapshots": total_snapshots,
                "total_change_records": total_changes,
                "competitors": competitor_stats,
                "database_size_mb": round(db_size / (1024 * 1024), 2)
            }