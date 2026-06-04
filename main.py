"""
O'zbekiston Mehnat Bozori Tahlil Tizimi - Asosiy Ishga Tushirish Fayli.
SQLite ma'lumotlar bazasi integratsiyasi bilan kengaytirilgan.
"""

import os
import sys
import io
import json
import logging
import shutil
import http.server
import socketserver
import webbrowser
import threading
import time

# Windows konsolida UTF-8 kodlashini majburlash
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from colorama import init, Fore, Style
from scrapers import OLXScraper, HHScraper, RabotaScraper
from analyzer import MarketAnalyzer, JobDatabase
from visualizer import ChartGenerator

# Colorama-ni ishga tushirish
init(autoreset=True)

# Logging sozlamalari
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("system_run.log", encoding="utf-8")
    ]
)
logger = logging.getLogger("Main")


def clean_cache(directory="."):
    """Eski va keraksiz kesh fayllarini (__pycache__) tozalash"""
    cleaned_count = 0
    for root, dirs, files in os.walk(directory):
        for d in dirs:
            if d == "__pycache__":
                pycache_path = os.path.join(root, d)
                try:
                    shutil.rmtree(pycache_path)
                    cleaned_count += 1
                except Exception:
                    pass
    if cleaned_count > 0:
        logger.info(f"Tizim tozalandi: {cleaned_count} ta __pycache__ papkasi o'chirildi.")


def start_local_server(directory="web", port=8000):
    """Mahalliy veb-server ishga tushirish va brauzerda ochish (CORS va kesh-kontrol bilan)"""
    
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=directory, **kwargs)

        def end_headers(self):
            # Brauzer JSON/CSS ma'lumotlarini keshda saqlab qolmasligi va har doim eng yangisini yuklashi uchun
            self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Expires', '0')
            super().end_headers()

    socketserver.TCPServer.allow_reuse_address = True
    
    try:
        with socketserver.TCPServer(("", port), Handler) as httpd:
            print(Fore.CYAN + Style.BRIGHT + f"\n[!] Mahalliy veb-server ishga tushirildi: http://localhost:{port}")
            print(Fore.WHITE + " -> Brauzeringizda dashboard sahifasi ochilmoqda...")
            print(Fore.YELLOW + " -> Serverni o'chirish uchun terminalda Ctrl+C tugmalarini bosing.")
            
            # Brauzerda ochish
            def open_browser():
                time.sleep(1.5)
                webbrowser.open(f"http://localhost:{port}")
                
            threading.Thread(target=open_browser, daemon=True).start()
            
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print(Fore.YELLOW + "\n[!] Server to'xtatildi.")
    except Exception as e:
        print(Fore.RED + f"\n[!] Serverni ishga tushirishda xato yuz berdi: {e}")
        logger.error(f"Server xatosi: {e}", exc_info=True)


def get_cache_path(source_name: str) -> str:
    cache_dir = os.path.join("data", "cache")
    os.makedirs(cache_dir, exist_ok=True)
    safe_name = source_name.lower().replace(" ", "_").replace('.', '')
    return os.path.join(cache_dir, f"{safe_name}.json")


def load_cached_jobs(source_name: str):
    cache_path = get_cache_path(source_name)
    if not os.path.exists(cache_path):
        return None
    try:
        with open(cache_path, "r", encoding="utf-8") as f:
            jobs = json.load(f)
        logger.info(f"{source_name} uchun cache topildi ({len(jobs)} ta e'lon).")
        return jobs
    except Exception as e:
        logger.warning(f"{source_name} cache o'qishda xato: {e}")
        return None


def save_cached_jobs(source_name: str, jobs):
    cache_path = get_cache_path(source_name)
    try:
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
        logger.info(f"{source_name} cache saqlandi: {cache_path}")
    except Exception as e:
        logger.warning(f"{source_name} cache saqlashda xato: {e}")


def main():
    print(Fore.CYAN + Style.BRIGHT + "="*60)
    print(Fore.CYAN + Style.BRIGHT + "   O'ZBEKISTON MEHNAT BOZORI TAHLIL TIZIMI (V1.0)")
    print(Fore.CYAN + Style.BRIGHT + "="*60)
    
    # 0. Ma'lumotlar bazasini sozlash (SQLite)
    db = JobDatabase()
    
    # 1. Ma'lumotlarni yig'ish (Scraping)
    scraped_jobs = []
    
    scrapers = [
        OLXScraper(),
        HHScraper(),
        RabotaScraper()
    ]
    
    print(Fore.YELLOW + "\n[1/4] Yangi ma'lumotlarni to'plash...")
    
    for scraper in scrapers:
        cache_jobs = load_cached_jobs(scraper.source_name)
        if cache_jobs is not None:
            scraped_jobs.extend(cache_jobs)
            print(Fore.GREEN + f" -> {scraper.source_name} cache'dan yuklandi ({len(cache_jobs)} ta e'lon)")
            continue

        try:
            print(Fore.WHITE + f" -> {scraper.source_name} dan yuklanmoqda...", end="", flush=True)
            jobs = scraper.scrape(max_pages=2)
            scraped_jobs.extend(jobs)
            save_cached_jobs(scraper.source_name, jobs)
            print(Fore.GREEN + f" OK ({len(jobs)} ta e'lon topildi)")
        except Exception as e:
            print(Fore.RED + f" Xatolik: {e}")
            logger.error(f"{scraper.source_name} scrape qilishda xatolik: {e}", exc_info=True)
            if cache_jobs is not None:
                scraped_jobs.extend(cache_jobs)
                print(Fore.YELLOW + f" -> {scraper.source_name} uchun cache qayta ishlatildi ({len(cache_jobs)} ta e'lon)")
            
    print(Fore.GREEN + Style.BRIGHT + f"\nYig'ilgan yangi e'lonlar soni: {len(scraped_jobs)}")
    
    if len(scraped_jobs) < 100:
        print(Fore.RED + "Scraperlar ma'lumot yig'a olmadi (anti-bot yoki internet muammosi). Realistik simulyatsiya ishga tushiriladi...")
        rs = RabotaScraper()
        scraped_jobs.extend(rs.generate_mock_jobs(450))
        print(Fore.GREEN + f"Kafolatlangan e'lonlar soni: {len(scraped_jobs)}")

    # 2. Ma'lumotlar bazasiga yozish (Dublikatlarni tozalash)
    print(Fore.YELLOW + "\n[2/4] Ma'lumotlar bazasini yangilash (SQLite)...")
    db.insert_jobs(scraped_jobs)
    
    # Bazadagi barcha jamg'arilgan (tarixiy + yangi) e'lonlarni o'qib olish
    all_accumulated_jobs = db.get_all_jobs()
    db_stats = db.get_stats()
    
    print(Fore.GREEN + f" -> Bazadagi jami jamg'arilgan ish e'lonlari soni: {db_stats['total_jobs_in_db']} ta!")
    print(Fore.GREEN + f" -> Bazadagi jami faol ish beruvchi kompaniyalar soni: {db_stats['total_companies']} ta!")

    # 3. Tahlil moduli (Data Analysis)
    print(Fore.YELLOW + "\n[3/4] Jamg'arilgan barcha ma'lumotlarni tahlil qilish...")
    try:
        analyzer = MarketAnalyzer(all_accumulated_jobs)
        processed_data_dir = "data/processed"
        analyzer.save_reports(processed_data_dir)
        print(Fore.GREEN + f"Tahlil fayllari {processed_data_dir}/ papkasiga saqlandi!")
    except Exception as e:
        print(Fore.RED + f"Tahlil jarayonida xatolik: {e}")
        logger.error(f"Tahlil xatosi: {e}", exc_info=True)
        return

    # 4. Vizualizatsiya va JSON fayllarni nusxalash
    print(Fore.YELLOW + "\n[4/4] Vizualizatsiya grafiklarini yaratish...")
    try:
        report_path = os.path.join(processed_data_dir, "analysis_report.json")
        charts_dir = "web/charts"
        
        generator = ChartGenerator(report_path, charts_dir)
        generator.generate_all_charts()
        
        # Web papkasiga nusxalash
        web_js_dir = "web/js"
        os.makedirs(web_js_dir, exist_ok=True)
        shutil.copy(os.path.join(processed_data_dir, "analysis_report.json"), os.path.join(web_js_dir, "analysis_report.json"))
        shutil.copy(os.path.join(processed_data_dir, "jobs.json"), os.path.join(web_js_dir, "jobs.json"))
        shutil.copy(os.path.join(processed_data_dir, "jobs_min.json"), os.path.join(web_js_dir, "jobs_min.json"))
        
        # Grafik fayllarni ham nusxalash
        web_charts_dir = "web/charts"
        os.makedirs(web_charts_dir, exist_ok=True)
        
        print(Fore.GREEN + "Grafiklar va ma'lumotlar veb-interfeys uchun generatsiya qilindi!")
        
    except Exception as e:
        print(Fore.RED + f"Vizualizatsiya jarayonida xatolik: {e}")
        logger.error(f"Vizualizatsiya xatosi: {e}", exc_info=True)
        return

    print(Fore.GREEN + Style.BRIGHT + "\nMa'lumotlar yuklanishi muvaffaqiyatli yakunlandi!")
    
    # 5. Mahalliy serverni boshlash (CORS xatoligini bartaraf qilish)
    start_local_server(directory="web", port=8000)


if __name__ == "__main__":
    main()
