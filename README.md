# 🇺🇿 O'zbekiston Mehnat Bozori Tahlil Tizimi

Ushbu loyiha O'zbekistondagi ish bozorini (vakansiyalarni) tahlil qilish uchun Python dasturlash tilida yozilgan maxsus tizimdir. Tizim **OLX.uz**, **HH.uz** (HeadHunter) va **Rabota.uz** saytlaridagi ish e'lonlarini to'playdi, ularni tahlil qiladi va natijalarni chiroyli, interaktiv Dashboard (Veb-sahifa) orqali vizual ko'rinishda taqdim etadi.

Zamonaviy brauzerlarning xavfsizlik qoidalariga ko'ra (CORS siyosati), kompyuterdagi static HTML sahifalar JSON ma'lumotlarini serverisiz o'qiy olmaydi. Ushbu muammoni hal qilish uchun Python skriptimiz ichiga **avtomatlashtirilgan mahalliy veb-server (localhost)** o'rnatilgan.

---

## 📋 Ishga tushirish uchun nimalar kerak?

Loyihani kompyuteringizda ishga tushirish uchun sizga faqat **Python** dasturi kerak bo'ladi. Agar kompyuteringizda Python bo'lmasa, uni quyidagicha o'rnating:

1. **Python-ni yuklab olish**: [python.org/downloads](https://www.python.org/downloads/) saytidan yuklab oling.
2. **O'rnatish**:
   > [!IMPORTANT]
   > O'rnatish oynasining pastki qismidagi **"Add python.exe to PATH"** opsiyasiga albatta **galochka (☑)** qo'ying va keyin **"Install Now"** tugmasini bosing.

---

## 🚀 Loyihani ishga tushirish (Bosqichma-bosqich)

Loyihani Github orqali terminalda klonlashingiz yoki to'g'ridan-to'g'ri yuklab olishingiz mumkin. Klonlash uchun:
```
https://github.com/SolijonSolayev/uzbekistan-labor-market.git
```

### 1-qadam: Loyiha papkasini ochish
1. `Win + E` tugmalarini bosing.
2. Tepada joylashgan manzil satriga yuqoridagi yo'lni nusxalab joylashtiring va `Enter` bosing.

### 2-qadam: Terminal yoki CMD-ni ochish
Loyiha papkasi ochiq turganda:
1. Explorer-ning yuqori qismidagi manzil satriga shunchaki `cmd` deb yozib `Enter` bosing.
2. Qora rangli buyruqlar paneli (Command Prompt) ochiladi.

### 3-qadam: Kerakli kutubxonalarni o'rnatish
Terminalga quyidagi buyruqni yozing va `Enter` ni bosing (faqat birinchi marta):

```bash
pip install -r requirements.txt
```

### 4-qadam: Tizimni va Veb-serverni ishga tushirish
Kutubxonalar o'rnatilgach, quyidagi buyruqni yozib `Enter` ni bosing:

```bash
python main.py
```

**Nima sodir bo'ladi?**
1. Dastur internetdan ish e'lonlarini yig'adi, tahlil qiladi va interaktiv grafiklarni chizadi.
2. Ish to'liq yakunlangach, dastur avtomatik ravishda **http://localhost:8000** manzilida mahalliy veb-serverni boshlaydi.
3. Brauzeringiz avtomatik ravishda ochilib, sizga chiroyli Dashboard-ni interaktiv grafiklar va barcha ish e'lonlari jadvali bilan CORS xatolarisiz to'liq ishlaydigan holatda ko'rsatadi!

*Serverni o'chirish uchun terminalda `Ctrl + C` tugmalarini bosing.*
