from pathlib import Path
import hashlib


def calculate_sha256(file_path: Path) -> str:
    """Fayl uchun SHA-256 xesh qiymatini hisoblaydi."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as file_obj:
        for block in iter(lambda: file_obj.read(1024 * 1024), b""):
            sha256_hash.update(block)
    return sha256_hash.hexdigest()
