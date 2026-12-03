import os
from pathlib import Path


def _load_env():
    """Charge les variables d'un fichier .env à la racine du projet si présent."""
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.is_file():
        env_path = Path.cwd() / ".env"
    if not env_path.is_file():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env()

isDevMode = False

GRAVITY = 35
FPS = 60
JUMP_VELOCITY = -14
MOVE_SPEED = 5
GRAVITY_ACCEL = 0.55
FISH_SPEED = 5
BIN_MOVE_SPEED = 2
BIN_TROWING_SPEED = 7

DB_CONFIG = {
    "host": os.getenv("DB_HOST", ""),
    "user": os.getenv("DB_USER", ""),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", ""),
}
