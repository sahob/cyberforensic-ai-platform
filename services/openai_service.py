import os
from typing import Any

from dotenv import load_dotenv

load_dotenv()


def _fallback_analysis(filename: str, file_hash: str, risk_result: dict[str, Any]) -> str:
    indicators = risk_result.get("indicators", [])
    if indicators:
        indicator_lines = "\n".join([f"- {item['name']}: {item['description']}" for item in indicators])
    else:
        indicator_lines = "- Аниқ хавф индикаторлари топилмади."

    return f"""OpenAI API калити топилмади ёки AI сўрови бажарилмади. Шунинг учун маҳаллий қоидага асосланган хулоса берилди.

1. Аниқланган шубҳали ҳолатлар:
{indicator_lines}

2. Эҳтимолий киберҳодиса тури:
Хавф даражаси: {risk_result.get('risk_level', 'номаълум')}. Хавф бали: {risk_result.get('risk_score', 0)}.

3. Рақамли далил сифатида аҳамияти:
{filename} файли рақамли далил сифатида сақланди. Унинг SHA-256 хеш қиймати: {file_hash}. Ушбу қиймат файл яхлитлигини кейинчалик қайта текшириш учун ишлатилади.

4. Тавсиялар:
- Аниқланган IP, user ва вақт белгиларини алоҳида текширинг.
- Агар муваффақиятсиз киришлар кўп бўлса, аккаунт паролини алмаштиринг ва MFA қўшинг.
- Агар upload/download/export белгилари бўлса, маълумот чиқиб кетиш эҳтимолини текширинг.
- Далил файлининг асл нусхасини ўзгартирмасдан сақланг.
"""


def generate_ai_analysis(
    log_text: str,
    risk_result: dict[str, Any],
    file_hash: str,
    filename: str,
) -> str:
    """OpenAI Responses API orqali ekspert xulosasi yaratadi.

    API key bo'lmasa yoki xatolik yuz bersa, fallback xulosa qaytariladi.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    if not api_key or api_key == "your_openai_api_key_here":
        return _fallback_analysis(filename, file_hash, risk_result)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        short_log = log_text[:6000]
        prompt = f"""
Сен рақамли криминалистика ва киберхавфсизлик бўйича экспертсан.
Қуйидаги лог-файл рақамли далил сифатида юкланган. Унга forensic нуқтаи назардан таҳлилий хулоса тайёрла.

Файл номи: {filename}
SHA-256 хеш: {file_hash}
Автоматик хавф баҳоси: {risk_result}

Лог матни:
{short_log}

Жавобни ўзбек тилида, кирилл ёзувида, қуйидаги тузилмада бер:
1. Аниқланган шубҳали ҳолатлар
2. Эҳтимолий киберҳужум ёки инцидент тури
3. Рақамли далил сифатида аҳамияти
4. Хавф даражаси ва асосланиши
5. Терговчи ёки ахборот хавфсизлиги мутахассиси учун амалий тавсиялар
"""
        response = client.responses.create(
            model=model,
            input=prompt,
        )
        return response.output_text
    except Exception as exc:  # noqa: BLE001
        fallback = _fallback_analysis(filename, file_hash, risk_result)
        return f"{fallback}\n\nOpenAI модули хабари: {exc}"
