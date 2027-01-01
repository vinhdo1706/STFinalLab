"""Một nơi duy nhất đọc cấu hình. File test không đọc biến môi trường trực tiếp."""
import json
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")                 # trên CI không có file này

ENV = os.getenv("TEST_ENV", "local")
_env = json.loads((ROOT / "config/environments.json").read_text(encoding="utf-8"))[ENV]

BASE_URL = os.getenv("BASE_URL", _env["base_url"])
TIMEOUT = _env["timeout"]                  # giây

PASSWORD = os.getenv("TEST_PASSWORD")
if not PASSWORD:
    raise RuntimeError("Thiếu TEST_PASSWORD: chép .env.example thành .env")
