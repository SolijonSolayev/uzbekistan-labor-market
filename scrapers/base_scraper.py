"""
Asosiy scraper sinfi - barcha scraper'lar shu sinfdan meros oladi.
"""

import requests
import time
import random
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """
    Barcha scraper'lar uchun asosiy sinf.
    HTTP so'rovlar, xatoliklarni boshqarish va umumiy metodlarni o'z ichiga oladi.
    """

    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    ]

    def __init__(self, source_name: str, base_url: str, delay: float = 2.0):
        self.source_name = source_name
        self.base_url = base_url
        self.delay = delay
        self.session = requests.Session()
        self.jobs_collected = []
        self._setup_session()

    def _setup_session(self):
        self.session.headers.update({
            "User-Agent": random.choice(self.USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "uz-UZ,uz;q=0.9,ru-RU;q=0.8,ru;q=0.7,en-US;q=0.6,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "DNT": "1",
        })

    def get_page(self, url: str, retries: int = 3) -> Optional[requests.Response]:
        for attempt in range(retries):
            try:
                self.session.headers["User-Agent"] = random.choice(self.USER_AGENTS)
                response = self.session.get(url, timeout=15)
                response.raise_for_status()
                time.sleep(self.delay + random.uniform(0.5, 1.5))
                return response
            except requests.exceptions.HTTPError as e:
                logger.warning(f"[{self.source_name}] HTTP xatosi: {e} - URL: {url}")
                if e.response and e.response.status_code == 429:
                    wait_time = (attempt + 1) * 5
                    time.sleep(wait_time)
            except requests.exceptions.ConnectionError as e:
                logger.warning(f"[{self.source_name}] Ulanish xatosi: {e}")
                time.sleep(3)
            except requests.exceptions.Timeout:
                logger.warning(f"[{self.source_name}] Vaqt tugadi: {url}")
                time.sleep(2)
            except Exception as e:
                logger.error(f"[{self.source_name}] Kutilmagan xato: {e}")
        return None

    def normalize_job(self,
                       title: str,
                       company: str = "",
                       salary_min: Optional[int] = None,
                       salary_max: Optional[int] = None,
                       currency: str = "UZS",
                       location: str = "",
                       category: str = "",
                       skills: List[str] = None,
                       description: str = "",
                       url: str = "",
                       posted_date: str = "") -> Dict:
        return {
            "source": self.source_name,
            "title": title.strip() if title else "",
            "company": company.strip() if company else "Noma'lum",
            "salary_min": salary_min,
            "salary_max": salary_max,
            "salary_avg": self._calc_avg_salary(salary_min, salary_max),
            "currency": currency,
            "location": location.strip() if location else "Noma'lum",
            "category": category.strip() if category else "Boshqa",
            "skills": skills or [],
            "description": description.strip() if description else "",
            "url": url,
            "posted_date": posted_date or datetime.now().strftime("%Y-%m-%d"),
            "scraped_at": datetime.now().isoformat(),
        }

    def _calc_avg_salary(self, salary_min: Optional[int], salary_max: Optional[int]) -> Optional[float]:
        if salary_min and salary_max:
            return (salary_min + salary_max) / 2
        elif salary_min:
            return float(salary_min)
        elif salary_max:
            return float(salary_max)
        return None

    @abstractmethod
    def scrape(self, max_pages: int = 5) -> List[Dict]:
        pass
