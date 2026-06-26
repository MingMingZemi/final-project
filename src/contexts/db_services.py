import hashlib
import os
import sqlite3
import threading
import time

from dotenv import load_dotenv

load_dotenv()


class DB_services:
    """Service class for handling database operations related to job listings and job accounts."""

    _local = threading.local()

    def __init__(self):
        """Initialize the database service"""
        self.db_name = os.getenv("DB_NAME")
        if not self.db_name:
            raise ValueError("DB_NAME environment variable is not set.")
        self._init_db()

    def _conn(self):
        """Get or create a thread-local SQLite connection."""
        if not getattr(self._local, "conn", None):
            self._local.conn = sqlite3.connect(
                self.db_name,
                timeout=30,
                isolation_level="IMMEDIATE",
                check_same_thread=False,
            )
            cur = self._local.conn.cursor()
            cur.execute("PRAGMA journal_mode=WAL;")
            cur.execute("PRAGMA busy_timeout = 5000;")
        return self._local.conn

    def _init_db(self):
        """Create required tables for job listings and job accounts if they do not exist."""
        with self._conn() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS job_listings(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL,
                    link TEXT UNIQUE,
                    job_title TEXT, company TEXT, location TEXT,
                    job_description TEXT, salary TEXT
                );
                CREATE TABLE IF NOT EXISTS job_accounts(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL, password TEXT NOT NULL, company TEXT NOT NULL
                );
            """
            )

    def _execute(self, sql, params=(), retries=3):
        """Execute a SQL statement with retries for locked database errors."""
        for attempt in range(retries):
            try:
                cur = self._conn().cursor()
                cur.execute(sql, params)
                self._conn().commit()
                return cur
            except sqlite3.OperationalError as e:
                # use exponential back-off for retrying
                if "locked" in str(e).lower() and attempt < retries - 1:
                    time.sleep(0.2 * (2**attempt))
                else:
                    raise

    def check_job_applied(self, description: str) -> bool:
        """Check if a job with the given description hash has already been applied to."""
        h = self.hash_description(description)
        cur = self._execute(
            "SELECT 1 FROM job_listings WHERE job_description=? LIMIT 1", (h,)
        )
        return cur.fetchone() is not None

    def store_job_info(
        self, email, link, job_title, company, location, description, salary
    ):
        """Store job listing information in the database."""
        h = self.hash_description(description)
        self._execute(
            """INSERT OR IGNORE INTO job_listings
               (email,link,job_title,company,location,job_description,salary)
               VALUES (?,?,?,?,?,?,?)""",
            (email, link, job_title, company, location, h, salary),
        )

    def add_new_job_account(self, email, password, company):
        """Add a new job account to the database."""
        self._execute(
            "INSERT INTO job_accounts(email,password,company) VALUES (?,?,?)",
            (email, password, company),
        )

    def check_job_account_exists(self, email, company):
        """Check if a job account exists for the given email and company."""
        cur = self._execute(
            "SELECT 1 FROM job_accounts WHERE email=? AND company=? LIMIT 1",
            (email, company),
        )
        return cur.fetchone() is not None

    def get_job_account(self, email, company):
        """Retrieve the password for a job account by email and company."""
        cur = self._execute(
            "SELECT password FROM job_accounts WHERE email=? AND company=?",
            (email, company),
        )
        row = cur.fetchone()
        return row[0] if row else None

    def clear_database(self):
        """
        Clear all job listings and job accounts from the database.
        """
        self._execute("DELETE FROM job_listings")
        self._execute("DELETE FROM job_accounts")

    @staticmethod
    def hash_description(desc: str):
        """Hash a job description string using SHA-256."""
        return hashlib.sha256(desc.encode()).hexdigest()
