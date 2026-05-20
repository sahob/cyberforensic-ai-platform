import re
from dataclasses import dataclass, asdict
from typing import Any


@dataclass
class Indicator:
    name: str
    description: str
    score: int
    severity: str


def _count(pattern: str, text: str) -> int:
    return len(re.findall(pattern, text, flags=re.IGNORECASE))


def detect_indicators(log_text: str) -> list[Indicator]:
    """Log matnidan asosiy kiberhodisa indikatorlarini qoidalar asosida aniqlaydi."""
    indicators: list[Indicator] = []
    text = log_text.lower()

    failed_login_count = _count(r"failed password|login failed|authentication failed|invalid password|failed login", text)
    if failed_login_count >= 3:
        indicators.append(
            Indicator(
                name="Brute-force эҳтимоли",
                description=f"Қисқа матнда {failed_login_count} та муваффақиятсиз кириш уриниши аниқланди.",
                score=35,
                severity="Юқори",
            )
        )
    elif failed_login_count > 0:
        indicators.append(
            Indicator(
                name="Муваффақиятсиз кириш",
                description=f"{failed_login_count} та муваффақиятсиз кириш уриниши қайд этилди.",
                score=15,
                severity="Паст",
            )
        )

    if re.search(r"unauthorized|access denied|permission denied|forbidden|401|403", text, flags=re.IGNORECASE):
        indicators.append(
            Indicator(
                name="Рухсатсиз кириш белгиси",
                description="Логда unauthorized/access denied/permission denied каби белгилар учради.",
                score=25,
                severity="Ўрта",
            )
        )

    if re.search(r"sudo|root|admin|privilege|escalation|administrator", text, flags=re.IGNORECASE):
        indicators.append(
            Indicator(
                name="Имтиёзлар билан боғлиқ фаолият",
                description="Admin/root/sudo/privilege escalation билан боғлиқ ҳаракатлар мавжуд.",
                score=20,
                severity="Ўрта",
            )
        )

    if re.search(r"delete|deleted|remove|removed|rm -rf|truncate|drop table", text, flags=re.IGNORECASE):
        indicators.append(
            Indicator(
                name="Маълумотни ўчириш белгиси",
                description="Файл, ёзув ёки маълумотларни ўчиришга оид ҳаракатлар аниқланди.",
                score=15,
                severity="Ўрта",
            )
        )

    if re.search(r"download|upload|export|dump|backup|archive|zip|tar.gz", text, flags=re.IGNORECASE):
        indicators.append(
            Indicator(
                name="Маълумот кўчириш/экспорт белгиси",
                description="Download, upload, export ёки backup/dump каби ҳаракатлар қайд этилган.",
                score=20,
                severity="Ўрта",
            )
        )

    if re.search(r"union select|select .* from|or 1=1|sql injection|drop table|information_schema", text, flags=re.IGNORECASE):
        indicators.append(
            Indicator(
                name="SQL injection эҳтимоли",
                description="SQL injection ҳужумига хос сўров ёки конструкциялар аниқланди.",
                score=30,
                severity="Юқори",
            )
        )

    if re.search(r"<script|javascript:|onerror=|xss|alert\(", text, flags=re.IGNORECASE):
        indicators.append(
            Indicator(
                name="XSS эҳтимоли",
                description="Cross-Site Scripting ҳужумига хос белгилар топилди.",
                score=25,
                severity="Ўрта",
            )
        )

    if re.search(r"malware|trojan|ransomware|payload|reverse shell|meterpreter|powershell -enc", text, flags=re.IGNORECASE):
        indicators.append(
            Indicator(
                name="Зарарли дастур фаолияти эҳтимоли",
                description="Malware/payload/reverse shell каби юқори хавфли белгилар мавжуд.",
                score=40,
                severity="Юқори",
            )
        )

    night_activity = _count(r"\b(00|01|02|03|04|05):[0-5][0-9]", text)
    if night_activity >= 2:
        indicators.append(
            Indicator(
                name="Ностандарт вақтда фаоллик",
                description="Тунги вақт оралиғида бир нечта фаоллик қайд этилди.",
                score=10,
                severity="Паст",
            )
        )

    external_ips = re.findall(r"\b(?!(10\.|127\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[0-1])\.))(?:\d{1,3}\.){3}\d{1,3}\b", text)
    if len(external_ips) >= 3:
        indicators.append(
            Indicator(
                name="Ташқи IP манзиллар фаоллиги",
                description=f"Логда {len(external_ips)} та ташқи IP манзилга ўхшаш ёзувлар аниқланди.",
                score=10,
                severity="Паст",
            )
        )

    return indicators


def calculate_risk(indicators: list[Indicator]) -> dict[str, Any]:
    total_score = min(sum(item.score for item in indicators), 100)

    if total_score >= 70:
        risk_level = "Юқори"
    elif total_score >= 40:
        risk_level = "Ўрта"
    elif total_score > 0:
        risk_level = "Паст"
    else:
        risk_level = "Аниқ хавф йўқ"

    return {
        "risk_score": total_score,
        "risk_level": risk_level,
        "indicators": [asdict(item) for item in indicators],
    }


def analyze_log_text(log_text: str) -> dict[str, Any]:
    indicators = detect_indicators(log_text)
    return calculate_risk(indicators)


def make_preview(log_text: str, max_chars: int = 2500) -> str:
    if len(log_text) <= max_chars:
        return log_text
    return log_text[:max_chars] + "\n... [матн қисқартирилди]"
