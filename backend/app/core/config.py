"""Uygulama ayarları. Tüm değerler ortam değişkeni ile değiştirilebilir."""
import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
SECRET_FILE = BACKEND_DIR / ".secret_key"


def _load_secret_key() -> str:
    """Oturum imzalama anahtarını ortamdan ya da yerel dosyadan okur; yoksa üretir."""
    if env_key := os.getenv("PERDEAI_SECRET_KEY"):
        return env_key
    if SECRET_FILE.exists():
        if stored := SECRET_FILE.read_text(encoding="utf-8").strip():
            return stored
    key = secrets.token_hex(32)
    SECRET_FILE.write_text(key, encoding="utf-8")
    return key


@dataclass(frozen=True)
class Settings:
    database_path: Path = field(
        default_factory=lambda: Path(os.getenv("PERDEAI_DB", BACKEND_DIR / "cinema.db"))
    )
    secret_key: str = field(default_factory=_load_secret_key)
    token_ttl_seconds: int = 12 * 60 * 60
    pbkdf2_iterations: int = field(
        default_factory=lambda: int(os.getenv("PERDEAI_PBKDF2_ITERATIONS", "600000"))
    )
    max_seats_per_booking: int = 6


settings = Settings()
