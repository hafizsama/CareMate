"""
CareMate - Application Configuration
Centralized configuration for the application.
"""

import os
from pathlib import Path

from dotenv import load_dotenv


# ==================================================
# BASE DIRECTORY
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

APP_NAME = os.getenv("APP_NAME", "CareMate")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
APP_ENV = os.getenv("APP_ENV", "development")

APP_DESCRIPTION = (
    "AI-powered health education and information assistant"
)


# ==================================================
# GOOGLE GEMINI CONFIGURATION
# ==================================================

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.1-flash-lite"
)

GEMINI_FALLBACK_MODEL = os.getenv(
    "GEMINI_FALLBACK_MODEL",
    "gemini-3.5-flash-lite"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "gemini-embedding-001"
)


# ==================================================
# AI CONFIGURATION
# ==================================================

TEMPERATURE = float(
    os.getenv("TEMPERATURE", "0.2")
)

MAX_OUTPUT_TOKENS = int(
    os.getenv("MAX_OUTPUT_TOKENS", "2048")
)


# ==================================================
# RAG CONFIGURATION
# ==================================================

CHUNK_SIZE = int(
    os.getenv("CHUNK_SIZE", "800")
)

CHUNK_OVERLAP = int(
    os.getenv("CHUNK_OVERLAP", "150")
)

TOP_K = int(
    os.getenv("TOP_K", "4")
)


# ==================================================
# DIRECTORY CONFIGURATION
# ==================================================

ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"

KNOWLEDGE_BASE_DIR = DATA_DIR / "knowledge_base"
VECTOR_STORE_DIR = DATA_DIR / "vector_store"

DOCS_DIR = BASE_DIR / "docs"


# ==================================================
# MEDICAL DISCLAIMER
# ==================================================

MEDICAL_DISCLAIMER = (
    "CareMate merupakan asisten edukasi kesehatan "
    "berbasis kecerdasan buatan. Informasi yang "
    "diberikan bukan diagnosis medis dan tidak "
    "menggantikan konsultasi dengan tenaga kesehatan "
    "profesional."
)


# ==================================================
# CONFIGURATION VALIDATION
# ==================================================

def validate_config():
    if not GOOGLE_API_KEY or GOOGLE_API_KEY in {
        "MASUKKAN_API_KEY_KAMU",
        "your_google_api_key_here",
    }:
        raise ValueError(
            "Google API Key belum dikonfigurasi."
        )

    if not 0 <= TEMPERATURE <= 2:
        raise ValueError(
            "Temperature harus berada antara 0 dan 2."
        )

    if MAX_OUTPUT_TOKENS <= 0:
        raise ValueError(
            "MAX_OUTPUT_TOKENS harus lebih dari 0."
        )

    if CHUNK_SIZE <= 0:
        raise ValueError(
            "CHUNK_SIZE harus lebih dari 0."
        )

    if not 0 <= CHUNK_OVERLAP < CHUNK_SIZE:
        raise ValueError(
            "CHUNK_OVERLAP tidak valid."
        )

    if TOP_K <= 0:
        raise ValueError(
            "TOP_K harus lebih dari 0."
        )

    return True
