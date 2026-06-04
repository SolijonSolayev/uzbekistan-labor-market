"""
SQLite ma'lumotlar bazasi bilan ishlash moduli.
Hech qanday server talab qilmaydi, ma'lumotlarni local faylda saqlaydi va dublikatlarni oldini oladi.
"""

import sqlite3
import json
import logging
import os
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class JobDatabase:
    """
    Python-ning o'rnatilgan SQLite kutubxonasi yordamida ishlaydi.
    Ma'lumotlar bazasi 'data/jobs.db' faylida saqlanadi.
    """

    def __init__(self, db_path: str = "data/jobs.db"):
        self.db_path = db_path
        # data papkasini yaratish
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        """Ma'lumotlar bazasini va jadvallarni yaratish"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT,
                    title TEXT,
                    company TEXT,
                    salary_min REAL,
                    salary_max REAL,
                    salary_avg REAL,
                    currency TEXT,
                    location TEXT,
                    category TEXT,
                    skills TEXT, -- JSON formatida saqlanadi
                    description TEXT,
                    url TEXT UNIQUE, -- Dublikatlarni oldini olish uchun yagona (UNIQUE)
                    posted_date TEXT,
                    scraped_at TEXT
                )
            """)
            conn.commit()

    def insert_jobs(self, jobs: List[Dict[str, Any]]) -> int:
        """
        Yangi e'lonlarni bazaga qo'shish.
        Agar e'lon avval qo'shilgan bo'lsa (URL orqali aniqlanadi), u o'tkazib yuboriladi.
        :param jobs: Ish e'lonlari ro'yxati
        :return: Yangi qo'shilgan e'lonlar soni
        ```python
        db = JobDatabase()
        db.insert_jobs(jobs)
        ```
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM jobs")
            before_count = cursor.fetchone()[0]

            records = []
            for job in jobs:
                records.append((
                    job["source"],
                    job["title"],
                    job["company"],
                    job.get("salary_min"),
                    job.get("salary_max"),
                    job.get("salary_avg"),
                    job.get("currency", "UZS"),
                    job["location"],
                    job["category"],
                    json.dumps(job.get("skills", []), ensure_ascii=False),
                    job.get("description", ""),
                    job["url"],
                    job.get("posted_date"),
                    job.get("scraped_at")
                ))

            cursor.executemany("""
                INSERT OR IGNORE INTO jobs (
                    source, title, company, salary_min, salary_max, salary_avg, 
                    currency, location, category, skills, description, url, 
                    posted_date, scraped_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, records)
            conn.commit()

            cursor.execute("SELECT COUNT(*) FROM jobs")
            after_count = cursor.fetchone()[0]

        inserted_count = after_count - before_count
        logger.info(f"Bazaga {inserted_count} ta yangi e'lon qo'shildi.")
        return inserted_count

    def get_all_jobs(self) -> List[Dict[str, Any]]:
        """Bazadagi barcha e'lonlarni o'qib olish"""
        jobs = []
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row  # Natijalarni dictionary shaklida olish
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs ORDER BY scraped_at DESC")
            rows = cursor.fetchall()
            for row in rows:
                job = dict(row)
                # JSON formatdagi skills ustunini Python ro'yxatiga aylantirish
                try:
                    job["skills"] = json.loads(job["skills"]) if job["skills"] else []
                except Exception:
                    job["skills"] = []
                # ID ustunini olib tashlash
                job.pop("id", None)
                jobs.append(job)
        return jobs

    def get_stats(self) -> Dict[str, Any]:
        """Bazaning statistikasi"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM jobs")
            total = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(DISTINCT company) FROM jobs")
            companies = cursor.fetchone()[0]
            
            return {
                "total_jobs_in_db": total,
                "total_companies": companies
            }
