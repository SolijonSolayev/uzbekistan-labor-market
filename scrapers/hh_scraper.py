"""
HH.uz (HeadHunter Uzbekistan) saytidan ish e'lonlarini yig'ish.
"""

import re
import json
import logging
from typing import List, Dict, Optional
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class HHScraper(BaseScraper):
    API_BASE = "https://api.hh.ru"
    UZBEKISTAN_AREA_ID = 97

    def __init__(self):
        super().__init__(
            source_name="HH.uz",
            base_url="https://hh.uz",
            delay=1.5
        )
        self.session.headers.update({
            "HH-User-Agent": "UzbekistanLaborMarketAnalyzer/1.0 (labor.market.uz@gmail.com)"
        })

    def scrape(self, max_pages: int = 3) -> List[Dict]:
        logger.info(f"[HH.uz] Scraping boshlandi (API usuli)")
        all_jobs = []

        search_params_list = [
            {"text": "разработчик", "area": self.UZBEKISTAN_AREA_ID},
            {"text": "бухгалтер", "area": self.UZBEKISTAN_AREA_ID},
            {"text": "менеджер", "area": self.UZBEKISTAN_AREA_ID},
            {"text": "водитель", "area": self.UZBEKISTAN_AREA_ID},
        ]

        for params in search_params_list:
            for page in range(0, max_pages):
                params_copy = dict(params)
                params_copy["page"] = page
                params_copy["per_page"] = 20
                jobs = self._fetch_vacancies(params_copy)
                if not jobs:
                    break
                all_jobs.extend(jobs)
        return all_jobs

    def _fetch_vacancies(self, params: dict) -> List[Dict]:
        url = f"{self.API_BASE}/vacancies"
        try:
            response = self.get_page(url + "?" + "&".join(f"{k}={v}" for k, v in params.items()))
            if not response:
                return []
            data = response.json()
            items = data.get("items", [])
            jobs = []
            for item in items:
                job = self._parse_vacancy(item)
                if job:
                    jobs.append(job)
            return jobs
        except Exception as e:
            logger.error(f"[HH.uz] Vakansiyalar olishda xato: {e}")
            return []

    def _parse_vacancy(self, item: dict) -> Optional[Dict]:
        try:
            title = item.get("name", "")
            if not title:
                return None

            employer = item.get("employer", {})
            company = employer.get("name", "") if employer else ""

            salary = item.get("salary") or {}
            salary_min = salary.get("from")
            salary_max = salary.get("to")
            currency = salary.get("currency", "UZS")

            if currency == "RUR":
                salary_min = int(salary_min * 145) if salary_min else None
                salary_max = int(salary_max * 145) if salary_max else None
                currency = "UZS"
            elif currency == "USD":
                salary_min = int(salary_min * 12700) if salary_min else None
                salary_max = int(salary_max * 12700) if salary_max else None
                currency = "UZS"

            area = item.get("area", {})
            location = area.get("name", "") if area else ""

            professional_roles = item.get("professional_roles", [])
            category = professional_roles[0].get("name", "Boshqa") if professional_roles else "Boshqa"

            snippet = item.get("snippet", {})
            requirement_text = snippet.get("requirement", "") or ""
            responsibility_text = snippet.get("responsibility", "") or ""
            combined_text = f"{title} {requirement_text} {responsibility_text}"
            skills = self._extract_skills_from_text(combined_text)

            return self.normalize_job(
                title=title,
                company=company,
                salary_min=salary_min,
                salary_max=salary_max,
                currency=currency,
                location=self._normalize_location(location),
                category=self._normalize_category(category),
                skills=skills,
                description=requirement_text[:300],
                url=item.get("alternate_url", ""),
                posted_date=item.get("published_at", "")[:10],
            )
        except Exception as e:
            logger.error(f"[HH.uz] Vakansiya tahlilida xato: {e}")
            return None

    def _extract_skills_from_text(self, text: str) -> List[str]:
        skill_patterns = {
            "Python": r"\bpython\b",
            "Java": r"\bjava\b(?!script)",
            "JavaScript": r"\bjavascript\b|\bjs\b",
            "PHP": r"\bphp\b",
            "SQL": r"\bsql\b|\bpostgresql\b|\bmysql\b",
            "React": r"\breact\b",
            "Vue.js": r"\bvue\.?js\b|\bvue\b",
            "Node.js": r"\bnode\.?js\b",
            "C#": r"\bc#\b|\bc sharp\b",
            "C++": r"\bc\+\+\b",
            "1C": r"\b1c\b|\b1с\b",
            "Excel": r"\bexcel\b|\bms office\b",
            "AutoCAD": r"\bautocad\b",
            "Photoshop": r"\bphotoshop\b|\badobe\b",
            "Git": r"\bgit\b|\bgithub\b",
            "Docker": r"\bdocker\b|\bkubernetes\b",
            "Linux": r"\blinux\b|\bubuntu\b",
            "English": r"\benglish\b|\bинглиz\b",
            "Russian": r"\brussian\b|\bрусский\b",
            "Buxgalteriya": r"\bбухгалт\w*\b|\bbuxgalt\w*\b",
        }
        found_skills = []
        text_lower = text.lower()
        for skill, pattern in skill_patterns.items():
            if re.search(pattern, text_lower):
                found_skills.append(skill)
        return found_skills

    def _normalize_location(self, location: str) -> str:
        location_map = {
            "Ташкент": "Toshkent",
            "Самарканд": "Samarqand",
            "Наманган": "Namangan",
            "Андижан": "Andijon",
            "Бухара": "Buxoro",
            "Фергана": "Farg'ona",
            "Нукус": "Nukus",
            "Карши": "Qarshi",
            "Термез": "Termiz",
            "Коканд": "Qo'qon",
        }
        return location_map.get(location, location)

    def _normalize_category(self, category: str) -> str:
        category_lower = category.lower()
        if any(w in category_lower for w in ["разраб", "програм", "it", "информ"]):
            return "IT / Texnologiya"
        elif any(w in category_lower for w in ["бухгалт", "финанс", "аудит"]):
            return "Moliya / Buxgalteriya"
        elif any(w in category_lower for w in ["продаж", "маркет", "торgov"]):
            return "Savdo / Marketing"
        elif any(w in category_lower for w in ["руковод", "директор", "управлен"]):
            return "Boshqaruv"
        elif any(w in category_lower for w in ["строит", "архит"]):
            return "Qurilish"
        elif any(w in category_lower for w in ["учит", "obraz", "препод"]):
            return "Ta'lim"
        elif any(w in category_lower for w in ["медиц", "врач"]):
            return "Tibbiyot"
        elif any(w in category_lower for w in ["водит", "логист"]):
            return "Transport"
        else:
            return "Boshqa"
