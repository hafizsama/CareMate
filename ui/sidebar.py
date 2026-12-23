from typing import TYPE_CHECKING

import streamlit as st

if TYPE_CHECKING:
    from services.chat_service import ChatService


# =========================================================
# NAVIGATION CONFIGURATION
# =========================================================

NAVIGATION_ITEMS = {
    "chat": "Percakapan",
    "knowledge": "Knowledge Base",
    "about": "Tentang CareMate",
}

DEFAULT_PAGE = "chat"


# =========================================================
# SESSION STATE
# =========================================================

def initialize_sidebar_state() -> None:
    """Menyiapkan session state untuk sidebar."""

    defaults = {
        "current_page": DEFAULT_PAGE,
        "confirm_clear_history": False,
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value

    if (
        st.session_state.current_page
        not in NAVIGATION_ITEMS
    ):
        st.session_state.current_page = DEFAULT_PAGE


# =========================================================
# BRAND
# =========================================================

def render_brand() -> None:
    """Menampilkan identitas CareMate."""

    st.markdown(
        """
        <div class="cm-sidebar-brand">
            <div class="cm-sidebar-brand-title">
                CareMate
            </div>
            <div class="cm-sidebar-brand-subtitle">
                AI Health Assistant
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_label(label: str) -> None:
    """Menampilkan judul bagian sidebar."""

    st.caption(label.upper())


# =========================================================
# NEW CONVERSATION
# =========================================================

def render_new_conversation(
    chat_service: "ChatService",
) -> None:
    """Menampilkan tombol percakapan baru."""

    if st.button(
        "Percakapan baru",
        icon=":material/add:",
        type="primary",
        use_container_width=True,
        key="cm_new_conversation",
    ):

        chat_service.reset_session()

        st.session_state.current_page = "chat"

        st.session_state.confirm_clear_history = False

        st.session_state.pop(
            "cm_memory_enabled",
            None,
        )

        st.rerun()


# =========================================================
# NAVIGATION
# =========================================================

def render_navigation() -> str:
    """Menampilkan navigasi utama CareMate."""

    render_section_label("Menu utama")

    icons = {
        "chat": ":material/chat:",
        "knowledge": ":material/menu_book:",
        "about": ":material/info:",
    }

    for page_key, page_label in NAVIGATION_ITEMS.items():

        is_active = (
            st.session_state.current_page == page_key
        )

        if st.button(
            page_label,
            icon=icons[page_key],
            type="primary" if is_active else "secondary",
            use_container_width=True,
            key=f"cm_nav_{page_key}",
        ):

            st.session_state.current_page = page_key

            st.rerun()

    return st.session_state.current_page


# =========================================================
# CONVERSATION MEMORY
# =========================================================

def render_memory_settings(
    chat_service: "ChatService",
) -> None:
    """Menampilkan pengaturan conversation memory."""

    render_section_label("Pengaturan privasi")

    memory_info = chat_service.get_memory_info()

    current_enabled = bool(
        memory_info.get("enabled", False)
    )

    enabled = st.toggle(
        "Conversation memory",
        value=current_enabled,
        key="cm_memory_enabled",
        help=(
            "Mengizinkan CareMate menggunakan konteks "
            "percakapan dalam sesi yang sedang berlangsung."
        ),
    )

    if enabled != current_enabled:

        chat_service.set_memory_enabled(enabled)

        st.rerun()

    if enabled:

        st.caption(
            "Memory aktif. Konteks percakapan dapat "
            "digunakan untuk pertanyaan lanjutan."
        )

    else:

        st.caption(
            "Memory nonaktif. Pertanyaan tidak menggunakan "
            "conversation memory."
        )

    st.caption(
        "Conversation memory berbeda dengan riwayat "
        "percakapan yang ditampilkan pada halaman chat."
    )

    st.caption(
        "Hindari memasukkan informasi kesehatan pribadi "
        "atau data identitas yang sensitif."
    )


# =========================================================
# CLEAR HISTORY
# =========================================================

def render_clear_history(
    chat_service: "ChatService",
) -> None:
    """Menampilkan kontrol penghapusan riwayat."""

    if st.button(
        "Hapus riwayat",
        icon=":material/delete:",
        use_container_width=True,
        key="cm_clear_history",
    ):

        st.session_state.confirm_clear_history = True

    if st.session_state.confirm_clear_history:

        st.warning(
            "Hapus seluruh riwayat percakapan "
            "dan reset sesi saat ini?"
        )

        confirm_col, cancel_col = st.columns(2)

        with confirm_col:

            if st.button(
                "Hapus",
                type="primary",
                use_container_width=True,
                key="cm_confirm_clear",
            ):

                chat_service.reset_session()

                st.session_state.confirm_clear_history = False

                st.session_state.pop(
                    "cm_memory_enabled",
                    None,
                )

                st.rerun()

        with cancel_col:

            if st.button(
                "Batal",
                use_container_width=True,
                key="cm_cancel_clear",
            ):

                st.session_state.confirm_clear_history = False

                st.rerun()


# =========================================================
# SESSION INFORMATION
# =========================================================

def render_session_information(
    chat_service: "ChatService",
) -> None:
    """Menampilkan informasi sesi pengguna."""

    render_section_label("Informasi sesi")

    statistics = chat_service.get_statistics()

    memory_info = chat_service.get_memory_info()

    total_requests = statistics.get(
        "total_requests",
        0,
    )

    history_count = statistics.get(
        "history_count",
        0,
    )

    memory_enabled = memory_info.get(
        "enabled",
        False,
    )

    with st.expander(
        "Detail sesi",
        expanded=False,
    ):

        st.write(
            f"Total permintaan: {total_requests}"
        )

        st.write(
            f"Riwayat percakapan: {history_count}"
        )

        st.write(
            "Conversation memory: "
            + (
                "Aktif"
                if memory_enabled
                else "Nonaktif"
            )
        )

        st.write(
            "Penyimpanan memory: "
            + str(
                memory_info.get(
                    "storage_type",
                    "in_memory",
                )
            )
        )


# =========================================================
# FOOTER
# =========================================================

def render_sidebar_footer() -> None:
    """Menampilkan footer sidebar."""

    st.markdown(
        """
        <div class="cm-footer">
            <strong>CareMate v1.0.0</strong>
            <br>
            AI Health Assistant
            <br><br>
            Informasi edukatif, bukan pengganti
            konsultasi dengan tenaga kesehatan.
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# MAIN SIDEBAR RENDERER
# =========================================================

def render_sidebar(
    chat_service: "ChatService",
) -> str:
    """Merender seluruh komponen sidebar CareMate."""

    initialize_sidebar_state()

    with st.sidebar:

        render_brand()

        render_new_conversation(chat_service)

        st.divider()

        current_page = render_navigation()

        st.divider()

        render_memory_settings(chat_service)

        render_clear_history(chat_service)

        st.divider()

        render_session_information(chat_service)

        render_sidebar_footer()

    return current_page


# =========================================================
# SIDEBAR INFORMATION
# =========================================================

def get_sidebar_info() -> dict:
    """Mengambil informasi konfigurasi sidebar."""

    return {
        "component": "CareMate Sidebar",
        "version": "1.0.0",
        "default_page": DEFAULT_PAGE,
        "navigation_items": NAVIGATION_ITEMS.copy(),
        "total_pages": len(NAVIGATION_ITEMS),
        "new_conversation": True,
        "memory_control": True,
        "clear_history_confirmation": True,
        "session_information": True,
    }
