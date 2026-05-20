# CyberForensic AI Platform

**CyberForensic AI Platform** — кибер жиноят изларини аниқлаш учун сунъий интеллектга асосланган рақамли криминалистика веб-платформаси.

Платформа магистрлик иши доирасида қуйидаги вазифаларни бажаради:

- LOG/TXT/CSV/JSON файлларни қабул қилиш;
- юкланган файл учун SHA-256 хеш қийматини ҳисоблаш;
- brute-force, unauthorized access, privilege escalation, data export, SQL injection, XSS ва malware белгиларига оид индикаторларни аниқлаш;
- хавф даражасини 0–100 балл оралиғида баҳолаш;
- OpenAI API орқали ўзбек тилида эксперт хулосасини шакллантириш;
- таҳлил натижаларини SQLite базасида сақлаш;
- HTML ҳисоботни юклаб олиш;
- GitHub ва Render орқали онлайн deployment қилиш.

## 1. Лойиҳа структураси

```text
cyberforensic-ai-platform/
├── main.py
├── database.py
├── requirements.txt
├── render.yaml
├── Procfile
├── .env.example
├── .gitignore
├── services/
│   ├── analyzer.py
│   └── openai_service.py
├── utils/
│   └── hashing.py
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── result.html
│   ├── history.html
│   ├── detail.html
│   └── report.html
├── static/
│   └── styles.css
├── samples/
│   ├── sample_bruteforce.log
│   └── sample_web_attack.log
├── uploads/
└── reports/
```

## 2. Local ishga tushirish

### 2.1. Virtual environment yaratish

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

### 2.2. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 2.3. `.env` faylini yaratish

```bash
copy .env.example .env
```

macOS/Linux:

```bash
cp .env.example .env
```

`.env` ichiga OpenAI API key yoziladi:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4.1-mini
DATABASE_PATH=cyberforensic.db
MAX_UPLOAD_SIZE_MB=2
```

API key kiritilmasa ham platforma ishlaydi, lekin OpenAI xulosasi o'rniga mahalliy qoidaga asoslangan fallback xulosa chiqadi.

### 2.4. Dasturni ishga tushirish

```bash
uvicorn main:app --reload
```

Brauzerda oching:

```text
http://127.0.0.1:8000
```

## 3. Test qilish

`samples/sample_bruteforce.log` faylini platformaga yuklang.

Kutiladigan natija:

- Brute-force ehtimoli;
- Ruxsatsiz kirish belgisi;
- Imtiyozlar bilan bog'liq faoliyat;
- Ma'lumot ko'chirish/eksport belgisi;
- Yuqori xavf darajasi;
- SHA-256 xesh;
- AI yoki fallback ekspert xulosasi.

## 4. GitHub'ga yuklash

```bash
git init
git add .
git commit -m "Initial CyberForensic AI Platform"
git branch -M main
git remote add origin https://github.com/USERNAME/cyberforensic-ai-platform.git
git push -u origin main
```

## 5. Render deployment

Render'da yangi **Web Service** yarating va GitHub repository'ni ulang.

Sozlamalar:

| Setting | Qiymat |
|---|---|
| Language | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |

Environment variables:

```text
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4.1-mini
DATABASE_PATH=cyberforensic.db
MAX_UPLOAD_SIZE_MB=2
```

## 6. Ilmiy ishda foydalanish uchun tavsif

Ushbu platforma kiber jinoiy faoliyat izlarini aniqlashda raqamli dalillarni avtomatik yig'ish, ularning yaxlitligini SHA-256 xesh orqali tekshirish, qoidaga asoslangan xavf indikatorlarini aniqlash hamda OpenAI API yordamida ekspert xulosasini shakllantirish imkonini beradi.

## 7. Asosiy endpointlar

| Endpoint | Vazifa |
|---|---|
| `/` | Fayl yuklash sahifasi |
| `/analyze` | Faylni tahlil qilish |
| `/history` | Oldingi tahlillar ro'yxati |
| `/evidence/{id}` | Bitta dalil bo'yicha batafsil natija |
| `/report/{id}` | HTML hisobotni yuklab olish |
| `/health` | Platforma holatini tekshirish |

## 8. Muhim xavfsizlik eslatmalari

- `.env` faylini GitHub'ga yuklamang.
- Haqiqiy tergov dalillarini demo muhitga yuklamang.
- API key faqat environment variable sifatida saqlanishi kerak.
- Dalilning asl nusxasi o'zgartirilmasligi lozim.
