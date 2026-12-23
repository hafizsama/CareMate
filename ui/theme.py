from pathlib import Path

import streamlit as st


# =========================================================
# PATH CONFIGURATION
# =========================================================

ROOT_DIR = Path(__file__).resolve().parent.parent

ASSETS_DIR = ROOT_DIR / "assets"

CSS_DIR = ASSETS_DIR / "css"

STYLE_PATH = CSS_DIR / "style.css"


# =========================================================
# STYLESHEET LOADER
# =========================================================

def load_global_css() -> bool:
    """Memuat stylesheet global CareMate."""

    if not STYLE_PATH.is_file():

        st.warning(
            "Stylesheet CareMate tidak ditemukan."
        )

        return False

    try:

        css = STYLE_PATH.read_text(
            encoding="utf-8-sig"
        )

        if not css.strip():

            st.warning(
                "Stylesheet CareMate masih kosong."
            )

            return False

        st.html(
            f"<style>\n{css}\n</style>"
        )

        return True

    except (OSError, UnicodeError):

        st.warning(
            "Stylesheet CareMate gagal dimuat."
        )

        return False


# =========================================================
# THEME INFORMATION
# =========================================================

def get_theme_info() -> dict:
    """Mengambil informasi design system CareMate."""

    stylesheet_exists = STYLE_PATH.is_file()

    stylesheet_size = (
        STYLE_PATH.stat().st_size
        if stylesheet_exists
        else 0
    )

    return {
        "theme_name": "CareMate Light",
        "theme_version": "1.0.0",
        "primary_color": "#0F766E",
        "primary_dark": "#115E59",
        "background_color": "#F8FAFC",
        "surface_color": "#FFFFFF",
        "text_color": "#1E293B",
        "stylesheet_path": str(STYLE_PATH),
        "stylesheet_exists": stylesheet_exists,
        "stylesheet_size_bytes": stylesheet_size,
        "responsive_styles": True,
    }
