# 🇺🇿 O'zbekiston Mehnat Bozori Tahlil Tizimi

Ushbu loyiha O'zbekistondagi ish bozorini (vakansiyalarni) tahlil qilish uchun Python dasturlash tilida yozilgan maxsus tizimdir. Tizim **OLX.uz**, **HH.uz** (HeadHunter) va **Rabota.uz** saytlaridagi[...]

Zamonaviy brauzerlarning xavfsizlik qoidalariga ko'ra (CORS siyosati), kompyuterdagi static HTML sahifalar JSON ma'lumotlarini serverisiz o'qiy olmaydi. Ushbu muammoni hal qilish uchun Python skrip[...]

---

## 📋 Ishga tushirish uchun nimalar kerak?

Loyihani kompyuteringizda ishga tushirish uchun sizga faqat **Python** dasturi kerak bo'ladi. Agar kompyuteringizda Python bo'lmasa, uni quyidagicha o'rnating:

1. **Python-ni yuklab olish**: [python.org/downloads](https://www.python.org/downloads/) saytidan yuklab oling.
2. **O'rnatish**:
   > [!IMPORTANT]
   > O'rnatish oynasining pastki qismidagi **"Add python.exe to PATH"** opsiyasiga albatta **galochka (☑)** qo'ying va keyin **"Install Now"** tugmasini bosing.

---

## 🚀 Loyihani ishga tushirish (Bosqichma-bosqich)

### 1-qadam: Loyiha kodini yuklab olish va terminalda ochish

Loyihani ikki usul bilan yuklab olishingiz mumkin:

**Usul A: Git terminali orqali (tavsiya etiladi)**
```bash
git clone https://github.com/SolijonSolayev/uzbekistan-labor-market.git
cd uzbekistan-labor-market
```

**Usul B: ZIP faylini to'g'ridan-to'g'ri yuklab olish**
1. GitHub repozitoriya sahifasiga o'ting
2. Verdashboard-da "Code" (yeşil tugma) → "Download ZIP" ni bosing
3. Yuklab olingan faylni o'zing xohlagan joyga ajrating
4. Terminal/CMD-ni ochib, loyiha papkasiga o'ting:
   ```bash
   cd path/to/uzbekistan-labor-market
   ```

### 2-qadam: Kerakli kutubxonalarni o'rnatish

Terminalda (loyiha papkasida) quyidagi buyruqni kiriting:

```bash
pip install -r requirements.txt
```

**Muhim**: Ushbu buyruqni faqat **birinchi marta** ishga tushurayotganda yozing. U barcha kerakli kutubxonalarni avtomatik ravishda o'rnatadi.

### 3-qadam: Tizimni ishga tushirish

Kutubxonalar o'rnatilgach, terminalda quyidagi buyruqni yozing:

```bash
python main.py
```

**Nima sodir bo'ladi?**
1. Dastur internetdan ish e'lonlarini yig'adi, tahlil qiladi va interaktiv grafiklarni chizadi.
2. Ish to'liq yakunlangach, dastur avtomatik ravishda **http://localhost:8000** manzilida mahalliy veb-serverni boshlaydi.
3. Brauzeringiz avtomatik ravishda ochilib, sizga chiroyli Dashboard-ni interaktiv grafiklar va barcha ish e'lonlari jadvali bilan CORS xatolarisiz to'liq ishlaydigan holatda ko'rsatadi!

*Serverni o'chirish uchun terminalda `Ctrl + C` tugmalarini bosing.*
