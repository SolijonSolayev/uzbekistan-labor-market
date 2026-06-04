"""
Plotly orqali grafik va diagrammalar generatsiya qilish moduli.
Qo'shimcha tahlil grafiklari (tajriba darajasi va eng faol kompaniyalar) bilan kengaytirilgan.
"""

import plotly.express as px
import pandas as pd
import json
import os


class ChartGenerator:
    def __init__(self, report_path: str, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        with open(report_path, "r", encoding="utf-8") as f:
            self.report = json.load(f)

    def generate_all_charts(self):
        self.plot_top_skills()
        self.plot_location_distribution()
        self.plot_category_distribution()
        self.plot_salary_statistics()
        self.plot_source_distribution()
        self.plot_experience_distribution()
        self.plot_top_companies()

    def plot_top_skills(self):
        skills_data = self.report.get("top_skills", [])
        if not skills_data:
            return
        df = pd.DataFrame(skills_data)
        fig = px.bar(
            df,
            x="count",
            y="skill",
            orientation="h",
            title="Eng ko'p talab qilinadigan ko'nikmalar (Top 15)",
            labels={"count": "E'lonlar soni", "skill": "Ko'nikma"},
            color="count",
            color_continuous_scale="Viridis",
            text="count"
        )
        fig.update_layout(
            yaxis={"categoryorder": "total ascending"},
            template="plotly_dark",
            paper_bgcolor='rgba(15,23,42,0.9)',
            plot_bgcolor='rgba(15,23,42,0.9)',
            font_color="#f1f5f9"
        )
        fig.write_html(os.path.join(self.output_dir, "top_skills.html"), include_plotlyjs='cdn')

    def plot_location_distribution(self):
        loc_data = self.report.get("locations", [])
        if not loc_data:
            return
        df = pd.DataFrame(loc_data[:10])
        fig = px.pie(
            df,
            values="count",
            names="location",
            title="Shaharlar bo'yicha ish o'rinlari taqsimoti (Top 10)",
            hole=0.4,
            color_discrete_sequence=px.colors.sequential.RdBu
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(15,23,42,0.9)',
            font_color="#f1f5f9"
        )
        fig.write_html(os.path.join(self.output_dir, "locations.html"), include_plotlyjs='cdn')

    def plot_category_distribution(self):
        cat_data = self.report.get("categories", [])
        if not cat_data:
            return
        df = pd.DataFrame(cat_data)
        fig = px.bar(
            df,
            x="category",
            y="count",
            title="Sohalar bo'yicha vakansiyalar soni",
            labels={"count": "E'lonlar soni", "category": "Soha"},
            color="count",
            color_continuous_scale="Blues"
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(15,23,42,0.9)',
            plot_bgcolor='rgba(15,23,42,0.9)',
            font_color="#f1f5f9",
            xaxis_tickangle=-45
        )
        fig.write_html(os.path.join(self.output_dir, "categories.html"), include_plotlyjs='cdn')

    def plot_salary_statistics(self):
        cat_data = self.report.get("categories", [])
        if not cat_data:
            return
        df = pd.DataFrame([c for c in cat_data if c["avg_salary"] > 0])
        if df.empty:
            return
        df["avg_salary_mln"] = df["avg_salary"] / 1000000
        fig = px.bar(
            df,
            x="category",
            y="avg_salary_mln",
            title="Sohalar bo'yicha o'rtacha maoshlar (Mln so'mda)",
            labels={"avg_salary_mln": "O'rtacha maosh (Mln UZS)", "category": "Soha"},
            color="avg_salary_mln",
            color_continuous_scale="Tealgrn",
            text=df["avg_salary_mln"].round(1)
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(15,23,42,0.9)',
            plot_bgcolor='rgba(15,23,42,0.9)',
            font_color="#f1f5f9",
            xaxis_tickangle=-45
        )
        fig.write_html(os.path.join(self.output_dir, "salaries.html"), include_plotlyjs='cdn')

    def plot_source_distribution(self):
        sources = self.report.get("sources", {})
        if not sources:
            return
        df = pd.DataFrame([{"Manba": k, "Soni": v} for k, v in sources.items()])
        fig = px.pie(
            df,
            values="Soni",
            names="Manba",
            title="Ma'lumot manbalari ulushi",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(15,23,42,0.9)',
            font_color="#f1f5f9"
        )
        fig.write_html(os.path.join(self.output_dir, "sources.html"), include_plotlyjs='cdn')

    def plot_experience_distribution(self):
        """Tajriba darajasi bo'yicha taqsimot donut grafigi"""
        exp_data = self.report.get("experience_distribution", [])
        if not exp_data:
            return
        df = pd.DataFrame(exp_data)
        fig = px.pie(
            df,
            values="count",
            names="level",
            title="Talab etiladigan tajriba darajasi",
            hole=0.5,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(15,23,42,0.9)',
            font_color="#f1f5f9"
        )
        fig.write_html(os.path.join(self.output_dir, "experience.html"), include_plotlyjs='cdn')

    def plot_top_companies(self):
        """Eng faol ish beruvchi kompaniyalar grafigi"""
        comp_data = self.report.get("top_companies", [])
        if not comp_data:
            return
        df = pd.DataFrame(comp_data)
        fig = px.bar(
            df,
            x="count",
            y="company",
            orientation="h",
            title="Eng faol ish beruvchilar (Top 10 kompaniya)",
            labels={"count": "Vakansiyalar soni", "company": "Kompaniya"},
            color="count",
            color_continuous_scale="Purples",
            text="count"
        )
        fig.update_layout(
            yaxis={"categoryorder": "total ascending"},
            template="plotly_dark",
            paper_bgcolor='rgba(15,23,42,0.9)',
            plot_bgcolor='rgba(15,23,42,0.9)',
            font_color="#f1f5f9"
        )
        fig.write_html(os.path.join(self.output_dir, "companies.html"), include_plotlyjs='cdn')
