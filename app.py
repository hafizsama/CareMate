import logging
import os

import streamlit as st

from core.bootstrap import ensure_knowledge_base

from services.chat_service import ChatService
from services.document_service import get_document_service

from ui.theme import load_global_css
from ui.sidebar import render_sidebar
from ui.chat_page import render_chat_page
from ui.knowledge_page import (
    render_knowledge_page,
    STATE_PREFIX,
)
from ui.about_page import render_about_page


# ==========================================================
# APPLICATION CONFIGURATION
# ==========================================================

APP_NAME = "CareMate"
APP_VERSION = "1.0.0"

DEFAULT_PAGE = "chat"

CHAT_SERVICE_KEY = "cm_app_chat_service"
DOCUMENT_SERVICE_KEY = "cm_app_document_service"

ACTIVE_REVISION_KEY = "cm_app_active_index_revision"

KNOWLEDGE_REVISION_KEY = (
    STATE_PREFIX + "index_revision"
)

KNOWLEDGE_DIRTY_KEY = (
    STATE_PREFIX + "index_dirty"
)

VALID_PAGES = {
    "chat",
    "knowledge",
    "about",
}

logger = logging.getLogger(__name__)


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

def configure_page() -> None:
    """Mengatur konfigurasi utama Streamlit."""

    st.set_page_config(
        page_title="CareMate - AI Health Assistant",
        page_icon=":material/health_and_safety:",
        layout="wide",
        initial_sidebar_state="expanded",
    )


# ==========================================================
# APPLICATION SETTINGS
# ==========================================================

def is_document_management_enabled() -> bool:
    """Memeriksa izin pengelolaan dokumen."""

    value = os.getenv(
        "CAREMATE_ALLOW_DOCUMENT_MANAGEMENT",
        "false",
    )

    return value.strip().lower() in {
        "true",
        "1",
        "yes",
        "on",
    }


# ==========================================================
# SESSION STATE
# ==========================================================

def initialize_application_state() -> None:
    """Menginisialisasi state aplikasi."""

    defaults = {
        ACTIVE_REVISION_KEY: 0,
        KNOWLEDGE_REVISION_KEY: 0,
        KNOWLEDGE_DIRTY_KEY: False,
    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value


# ==========================================================
# BACKEND SERVICES
# ==========================================================

def get_session_chat_service() -> ChatService:
    """Menyediakan ChatService untuk setiap sesi."""

    if CHAT_SERVICE_KEY not in st.session_state:

        st.session_state[CHAT_SERVICE_KEY] = (
            ChatService()
        )

    return st.session_state[CHAT_SERVICE_KEY]


def get_session_document_service():
    """Menyediakan DocumentService untuk setiap sesi."""

    if DOCUMENT_SERVICE_KEY not in st.session_state:

        st.session_state[DOCUMENT_SERVICE_KEY] = (
            get_document_service()
        )

    return st.session_state[DOCUMENT_SERVICE_KEY]


# ==========================================================
# KNOWLEDGE BASE SYNCHRONIZATION
# ==========================================================

def synchronize_knowledge_base() -> None:
    """Menyinkronkan ChatService dengan revisi index."""

    current_revision = st.session_state.get(
        KNOWLEDGE_REVISION_KEY,
        0,
    )

    active_revision = st.session_state.get(
        ACTIVE_REVISION_KEY,
        0,
    )

    if current_revision == active_revision:
        return

    previous_service = st.session_state.get(
        CHAT_SERVICE_KEY
    )

    memory_enabled = False

    if previous_service is not None:

        memory_enabled = bool(
            getattr(
                previous_service,
                "memory_enabled",
                False,
            )
        )

    # Membuat service baru agar menggunakan
    # knowledge base yang telah diperbarui.

    new_service = ChatService()

    new_service.set_memory_enabled(
        memory_enabled
    )

    st.session_state[CHAT_SERVICE_KEY] = (
        new_service
    )

    st.session_state[ACTIVE_REVISION_KEY] = (
        current_revision
    )

    st.toast(
        "Knowledge Base diperbarui. "
        "Sesi percakapan baru telah disiapkan.",
        icon=":material/check_circle:",
    )


# ==========================================================
# PAGE ROUTING
# ==========================================================

def normalize_page(page: str) -> str:
    """Memastikan halaman navigasi valid."""

    if page not in VALID_PAGES:

        return DEFAULT_PAGE

    return page


def render_current_page(
    page: str,
    chat_service: ChatService,
    document_service,
) -> None:
    """Menampilkan halaman sesuai navigasi."""

    page = normalize_page(page)

    if page == "chat":

        render_chat_page(
            chat_service
        )

    elif page == "knowledge":

        render_knowledge_page(
            document_service,
            allow_management=(
                is_document_management_enabled()
            ),
        )

    elif page == "about":

        render_about_page()


# ==========================================================
# ERROR HANDLING
# ==========================================================

def render_application_error() -> None:
    """Menampilkan pesan kesalahan yang aman."""

    st.error(
        "CareMate mengalami kendala saat "
        "menjalankan aplikasi."
    )

    st.markdown(
        """
        Silakan coba kembali beberapa saat lagi.

        Jika masalah masih terjadi, hubungi
        pengelola aplikasi.
        """
    )

    if st.button(
        "Coba kembali",
        key="cm_app_retry",
        type="primary",
    ):

        st.rerun()


# ==========================================================
# APPLICATION INFORMATION
# ==========================================================

def get_application_info() -> dict:
    """Menghasilkan informasi aplikasi."""

    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "framework": "Streamlit",
        "default_page": DEFAULT_PAGE,
        "total_pages": len(VALID_PAGES),
        "navigation": sorted(VALID_PAGES),
        "session_based_services": True,
        "knowledge_base_synchronization": True,
        "global_theme": True,
        "error_handling": True,
        "document_management_enabled": (
            is_document_management_enabled()
        ),
    }


# ==========================================================
# MAIN APPLICATION
# ==========================================================

def main() -> None:
    """Entry point utama CareMate."""

    configure_page()

try:

        load_global_css()

        with st.spinner(
        "Menyiapkan basis pengetahuan CareMate..."
    ):
            ensure_knowledge_base()

        initialize_application_state()

        synchronize_knowledge_base()

        chat_service = (
            get_session_chat_service()
        )

        document_service = (
            get_session_document_service()
        )

        current_page = render_sidebar(
            chat_service
        )

        render_current_page(
            page=current_page,
            chat_service=chat_service,
            document_service=document_service,
        )

except Exception:

        logger.exception(
            "CareMate application execution failed."
        )

        render_application_error()


# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    main()