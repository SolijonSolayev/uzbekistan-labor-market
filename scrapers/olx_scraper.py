"""
OLX.uz saytidan ish e'lonlarini yig'ish moduli.
"""

import re
import logging
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class OLXScraper(BaseScraper):
    CATEGORIES = {
        "it": "it-telekommunikatsii",
        "finance": "finansy-buhgalteriya",
        "sales": "prodazhi",
        "management": "top-menedzhment",
        "construction": "stroitelstvo",
        "education": "obrazovanie",
        "medicine": "medicina",
        "transport": "transport",
    }

    def __init__(self):
        super().__init__(
            source_name="OLX.uz",
            base_url="https://www.olx.uz",
            delay=2.5
        )

    def scrape(self, max_pages: int = 3) -> List[Dict]:
        logger.info(f"[OLX.uz] Scraping boshlandi, max_pages={max_pages}")
        all_jobs = []

        for category_key, category_slug in self.CATEGORIES.items():
            for page in range(1, max_pages + 1):
                url = f"{self.base_url}/rabota/{category_slug}/?page={page}"
                jobs = self._scrape_listing_page(url, category_key)
                if not jobs:
                    break
                all_jobs.extend(jobs)
        self.jobs_collected = all_jobs
        return all_jobs

    def _scrape_listing_page(self, url: str, category: str) -> List[Dict]:
        response = self.get_page(url)
        if not response:
            return []

        try:
            soup = BeautifulSoup(response.text, "lxml")
            job_links = []
            cards = soup.select("div[data-cy='l-card']") or soup.select(".offer-wrapper")
            for card in cards:
                link_tag = card.select_one("a[href]")
                if link_tag:
                    href = link_tag.get("href", "")
                    if href and "/d/" in href:
                        full_url = f"{self.base_url}{href}" if href.startswith("/") else href
                        job_links.append(full_url)

            jobs = []
            for job_url in job_links[:5]:
                job_data = self._scrape_job_detail(job_url, category)
                if job_data:
                    jobs.append(job_data)
            return jobs
        except Exception as e:
            logger.error(f"[OLX.uz] Ro'yxat tahlilida xato: {e}")
            return []

    def _scrape_job_detail(self, url: str, category: str) -> Optional[Dict]:
        response = self.get_page(url)
        if not response:
            return None

        try:
            soup = BeautifulSoup(response.text, "lxml")
            title_tag = soup.select_one("h4.css-1juynto") or soup.select_one("h1")
            title = title_tag.get_text(strip=True) if title_tag else ""
            if not title:
                return None

            company_tag = soup.select_one(".css-1lcz93o") or soup.select_one("[data-testid='user-profile-link']")
            company = company_tag.get_text(strip=True) if company_tag else ""

            description_tag = soup.select_one("div[data-cy='ad_description']") or soup.select_one(".css-bgzo2k")
            description = description_tag.get_text(strip=True) if description_tag else ""
            salary_min, salary_max = self._extract_salary(description)

            location_tag = soup.select_one("p[data-testid='location-date']") or soup.select_one(".css-1cju8pu")
            location = ""
            if location_tag:
                location = self._extract_location(location_tag.get_text(strip=True))

            skills = self._extract_skills(description + " " + title)
            return self.normalize_job(
                title=title,
                company=company,
                salary_min=salary_min,
                salary_max=salary_max,
                location=location,
                category=self._map_category(category),
                skills=skills,
                description=description[:300],
                url=url,
            )
        except Exception as e:
            logger.error(f"[OLX.uz] E'lon tahlilida xato ({url}): {e}")
            return None

    def _extract_salary(self, text: str):
        if not text:
            return None, None
        patterns = [
            r"(\d[\d\s]*)\s*-\s*(\d[\d\s]*)\s*(so['\u02bc]m|uzs|mlrd|mln)",
            r"от\s*(\d[\d\s]*)\s*до\s*(\d[\d\s]*)",
            r"(\d[\d\s]*)\s*(so['\u02bc]m|uzs)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                try:
                    groups = match.groups()
                    val1 = int(re.sub(r'\s', '', groups[0]))
                    if len(groups) > 2 and re.match(r'\d', str(groups[1] or "")):
                        val2 = int(re.sub(r'\s', '', groups[1]))
                        return min(val1, val2), max(val1, val2)
                    return val1, val1
                except (ValueError, IndexError):
                    pass
        return None, None

    def _extract_location(self, text: str) -> str:
        cities = [
            "Toshkent", "Samarqand", "Namangan", "Andijon", "Buxoro",
            "Qo'qon", "Nukus", "Qarshi", "Termiz", "Farg'ona",
            "Chirchiq", "Olmaliq", "Jizzax", "Sirdaryo", "Navoiy",
        ]
        text_lower = text.lower()
        for city in cities:
            if city.lower() in text_lower:
                return city
        return text.split(",")[0].strip() if "," in text else text.strip()

    def _extract_skills(self, text: str) -> List[str]:
        skill_keywords = {
            "Python": ["python"],
            "JavaScript": ["javascript", "js"],
            "SQL": ["sql", "postgresql", "mysql"],
            "Excel": ["excel", "microsoft office"],
            "1C": ["1c", "1с"],
            "Buxgalteriya": ["buxgalteriya", "buxgalter", "бухгалтер"],
            "Savdo": ["savdo", "sotuvchi", "sales"],
            "AutoCAD": ["autocad", "auto cad"],
            "Haydovchi": ["haydovchi", "водитель"],
            "Manager": ["manager", "menejer", "менеджер"],
        }
        found_skills = []
        text_lower = text.lower()
        for skill, keywords in skill_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    found_skills.append(skill)
                    break
        return list(set(found_skills))

    def _map_category(self, key: str) -> str:
        mapping = {
            "it": "IT / Texnologiya",
            "finance": "Moliya / Buxgalteriya",
            "sales": "Savdo / Marketing",
            "management": "Boshqaruv",
            "construction": "Qurilish",
            "education": "Ta'lim",
            "medicine": "Tibbiyot",
            "transport": "Transport",
        }
        return mapping.get(key, "Boshqa")
