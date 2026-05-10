"""Reads .env and store constants."""

import os

from dotenv import load_dotenv

load_dotenv()

ZVENOAI_API_KEY = os.getenv("ZVENOAI_API_KEY")

MODEL = "xiaomi/mimo-v2-flash"
