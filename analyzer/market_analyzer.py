"""
Ish e'lonlari tahlil moduli.
Batafsil tahlil qiladi (tajriba darajasi, soha dinamikasi, soft va hard ko'nikmalar).
"""

import pandas as pd
import json
import os
import re
import logging
from collections import Counter
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class MarketAnalyzer:
    """
    Pandas yordamida mehnat bozori ma'lumotlarini chuqur tahlil qiluvchi sinf.
    """

    # Hard skills ro'yxati
    HARD_SKILLS = [
        "Python", "JavaScript", "SQL", "Excel", "1C", "AutoCAD", "Git", "Docker",
        "React", "Node.js", "Java", "PHP", "Vue.js", "HTML", "CSS", "TypeScript",
        "Photoshop", "Illustrator", "Linux", "Kubernetes", "Buxgalteriya", "C#", "C++"
    ]

    # Soft skills ro'yxati
    SOFT_SKILLS = [
        "English", "Russian", "Manager", "Savdo", "Haydovchi", "Muloqot", "Taqdimot",
        "Jamoada ishlash", "Muzokara", "Liderlik", "Stressga chidamlilik", "Muammoni hal qilish"
    ]

    def __init__(self, jobs: List[Dict[str, Any]]):
        self.jobs = jobs
        self.df = pd.DataFrame(jobs)
        self._prepare_data()

    def _prepare_data(self):
        """Ma'lumotlarni tozalash va qo'shimcha ustunlarni hisoblash"""
        if self.df.empty:
            return

        self.df['salary_min'] = pd.to_numeric(self.df['salary_min'], errors='coerce')
        self.df['salary_max'] = pd.to_numeric(self.df['salary_max'], errors='coerce')
        self.df['salary_avg'] = pd.to_numeric(self.df['salary_avg'], errors='coerce')
        self.df['location'] = self.df['location'].fillna("Noma'lum").str.strip()
        self.df['category'] = self.df['category'].fillna("Boshqa").str.strip()

        # Tajriba darajasini aniqlash (Junior, Middle, Senior, Lead)
        self.df['experience_level'] = self.df.apply(self._determine_experience, axis=1)

    def _determine_experience(self, row) -> str:
        """Ish sarlavhasi va tavsifiga ko'ra tajriba darajasini aniqlash"""
        title = str(row.get('title', '')).lower()
        desc = str(row.get('description', '')).lower()
        text = title + " " + desc

        if any(w in text for w in ["lead", "team lead", "boshliq", "direktor", "chief"]):
            return "Lead / Boshliq"
        elif any(w in text for w in ["senior", "senor", "katta", "tajribali", "starshiy"]):
            return "Senior"
        elif any(w in text for w in ["junior", "jun", "yordamchi", "assistant", "boshlovchi"]):
            return "Junior"
        elif any(w in text for w in ["middle", "mid", "o'rta", "specialist", "mutaxassis"]):
            return "Middle"
        else:
            # Standart / no-spec bo'lsa o'rta daraja hisoblanadi
            return "Middle"

    def get_top_skills(self, limit: int = 15) -> List[Dict[str, Any]]:
        """Eng ko'p talab qilinadigan ko'nikmalar"""
        if self.df.empty or 'skills' not in self.df.columns:
            return []

        all_skills = []
        for skills_list in self.df['skills'].dropna():
            if isinstance(skills_list, list):
                all_skills.extend(skills_list)

        counter = Counter(all_skills)
        return [{"skill": skill, "count": count} for skill, count in counter.most_common(limit)]

    def get_skills_breakdown(self) -> Dict[str, List[Dict[str, Any]]]:
        """Hard va Soft ko'nikmalarni alohida guruhlash"""
        top_skills = self.get_top_skills(40)
        
        hard_list = []
        soft_list = []

        for item in top_skills:
            skill_name = item["skill"]
            if skill_name in self.HARD_SKILLS:
                hard_list.append(item)
            elif skill_name in self.SOFT_SKILLS:
                soft_list.append(item)
            else:
                # Default hard deb olish
                hard_list.append(item)

        return {
            "hard_skills": hard_list[:10],
            "soft_skills": soft_list[:10]
        }

    def get_location_distribution(self) -> List[Dict[str, Any]]:
        if self.df.empty:
            return []
        dist = self.df['location'].value_counts()
        return [{"location": loc, "count": int(count)} for loc, count in dist.items()]

    def get_experience_distribution(self) -> List[Dict[str, Any]]:
        """Tajriba darajasi bo'yicha e'lonlar taqsimoti"""
        if self.df.empty or 'experience_level' not in self.df.columns:
            return []
        dist = self.df['experience_level'].value_counts()
        return [{"level": lvl, "count": int(count)} for lvl, count in dist.items()]

    def get_salary_stats(self) -> Dict[str, Any]:
        if self.df.empty:
            return {"min": 0, "max": 0, "avg": 0, "total_with_salary": 0}
        valid_salaries = self.df[self.df['salary_avg'].notna() & (self.df['salary_avg'] > 0)]
        if valid_salaries.empty:
            return {"min": 0, "max": 0, "avg": 0, "total_with_salary": 0}
        s_min = float(valid_salaries['salary_min'].min()) if not pd.isna(valid_salaries['salary_min'].min()) else 0.0
        s_max = float(valid_salaries['salary_max'].max()) if not pd.isna(valid_salaries['salary_max'].max()) else 0.0
        s_avg = float(valid_salaries['salary_avg'].mean())
        return {
            "min": round(s_min, 2),
            "max": round(s_max, 2),
            "avg": round(s_avg, 2),
            "total_with_salary": len(valid_salaries)
        }

    def get_category_demand(self) -> List[Dict[str, Any]]:
        if self.df.empty:
            return []
        result = []
        groups = self.df.groupby('category')
        for name, group in groups:
            count = len(group)
            salaries = group[group['salary_avg'].notna() & (group['salary_avg'] > 0)]
            avg_salary = float(salaries['salary_avg'].mean()) if not salaries.empty else 0.0
            result.append({
                "category": name,
                "count": int(count),
                "avg_salary": round(avg_salary, 2)
            })
        result.sort(key=lambda x: x["count"], reverse=True)
        return result

    def get_source_distribution(self) -> Dict[str, int]:
        if self.df.empty:
            return {}
        return self.df['source'].value_counts().to_dict()

    def get_top_companies(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Eng faol ish beruvchi kompaniyalar ro'yxati"""
        if self.df.empty or 'company' not in self.df.columns:
            return []
        dist = self.df[self.df['company'] != "Noma'lum"]['company'].value_counts()
        return [{"company": comp, "count": int(count)} for comp, count in dist.items()][:limit]

    def generate_full_report(self) -> Dict[str, Any]:
        skills_breakdown = self.get_skills_breakdown()
        return {
            "total_jobs": len(self.df),
            "sources": self.get_source_distribution(),
            "salary_stats": self.get_salary_stats(),
            "top_skills": self.get_top_skills(15),
            "hard_skills": skills_breakdown["hard_skills"],
            "soft_skills": skills_breakdown["soft_skills"],
            "locations": self.get_location_distribution(),
            "experience_distribution": self.get_experience_distribution(),
            "categories": self.get_category_demand(),
            "top_companies": self.get_top_companies(10)
        }

    def save_reports(self, output_dir: str):
        os.makedirs(output_dir, exist_ok=True)
        # Barcha ma'lumotlar bilan export
        self.df.to_json(os.path.join(output_dir, "jobs.json"), orient="records", force_ascii=False, indent=2)
        
        # Dashboard yuklanishini tezlashtirish uchun faqat kerakli ustunlar bilan minimized JSON
        min_cols = ['source', 'title', 'company', 'salary_min', 'salary_max', 'salary_avg', 'currency', 'location', 'category', 'skills', 'experience_level', 'url', 'posted_date']
        cols_to_save = [col for col in min_cols if col in self.df.columns]
        self.df[cols_to_save].to_json(os.path.join(output_dir, "jobs_min.json"), orient="records", force_ascii=False, indent=2)
        
        self.df.to_csv(os.path.join(output_dir, "jobs.csv"), index=False, encoding="utf-8-sig")
        
        report = self.generate_full_report()
        with open(os.path.join(output_dir, "analysis_report.json"), "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        logger.info(f"Tahlil natijalari saqlandi: {output_dir}")
