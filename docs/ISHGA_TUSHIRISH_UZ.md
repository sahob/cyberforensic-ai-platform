# Қадамма-қадам ишга тушириш йўриқномаси

## 1-қадам. Папкага кириш

```bash
cd cyberforensic-ai-platform
```

## 2-қадам. Virtual environment яратиш

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

## 3-қадам. Кутубхоналарни ўрнатиш

```bash
pip install -r requirements.txt
```

## 4-қадам. `.env` тайёрлаш

```bash
copy .env.example .env
```

`.env` файлида OpenAI API key ни киритинг. Агар API key киритилмаса, платформа маҳаллий fallback таҳлил билан ишлайди.

## 5-қадам. Локал ишга тушириш

```bash
uvicorn main:app --reload
```

Браузерда очинг:

```text
http://127.0.0.1:8000
```

## 6-қадам. Demo логни юклаш

`samples/sample_bruteforce.log` файлини юкланг ва натижани кўринг.

## 7-қадам. GitHub'га юклаш

```bash
git init
git add .
git commit -m "Initial project"
git branch -M main
git remote add origin https://github.com/USERNAME/cyberforensic-ai-platform.git
git push -u origin main
```

## 8-қадам. Render'да deployment

- New + → Web Service;
- GitHub repository танланади;
- Build Command: `pip install -r requirements.txt`;
- Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`;
- Environment Variables бўлимига `OPENAI_API_KEY` қўшилади.
