
"""
CareMate - Chat Interface

Halaman percakapan AI Health Assistant.
Mengintegrasikan Chat Service, RAG, medical safety,
conversation memory, dan source citations.
"""

from html import escape
from typing import Any, Dict, List, TYPE_CHECKING

import streamlit as st


if TYPE_CHECKING:
    from services.chat_service import ChatService


# ==========================================================
# CONFIGURATION
# ==========================================================

COMPONENT_NAME = "CareMate Chat Interface"
COMPONENT_VERSION = "1.0.1"

MAX_QUESTION_LENGTH = 2000

MEDICAL_DISCLAIMER = (
    "CareMate menyediakan informasi kesehatan untuk tujuan "
    "edukasi dan bukan pengganti diagnosis, pengobatan, "
    "atau konsultasi dengan tenaga kesehatan profesional."
)

SUGGESTED_QUESTIONS = [
    {
        "title": "Kualitas tidur",
        "description": "Membangun kebiasaan tidur yang sehat.",
        "question": (
            "Bagaimana cara meningkatkan kualitas tidur?"
        ),
        "icon": ":material/bedtime:",
    },
    {
        "title": "Nutrisi sehat",
        "description": "Mengenal pola makan yang seimbang.",
        "question": (
            "Bagaimana cara menerapkan pola makan sehat "
            "dan seimbang?"
        ),
        "icon": ":material/nutrition:",
    },
    {
        "title": "Aktivitas fisik",
        "description": "Menjaga tubuh tetap aktif dan bugar.",
        "question": (
            "Apa manfaat aktivitas fisik secara rutin?"
        ),
        "icon": ":material/directions_run:",
    },
    {
        "title": "Kesehatan umum",
        "description": "Memahami informasi kesehatan dasar.",
        "question": (
            "Apa saja kebiasaan sehari-hari yang dapat "
            "membantu menjaga kesehatan tubuh?"
        ),
        "icon": ":material/favorite:",
    },
]


# ==========================================================
# SESSION STATE
# ==========================================================

def initialize_chat_state() -> None:
    """Menginisialisasi state khusus halaman percakapan."""

    defaults = {
        "cm_chat_pending_question": None,
        "cm_chat_processing": False,
        "cm_chat_error": None,
        "cm_chat_show_details": False,
        "cm_chat_remember_message": True,
        "cm_chat_session_id": None,
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


def synchronize_chat_session(
    chat_service: "ChatService",
) -> None:
    """Membersihkan state UI ketika sesi percakapan berubah."""

    memory_info = chat_service.get_memory_info()

    current_session_id = memory_info.get("session_id")

    previous_session_id = st.session_state.get(
        "cm_chat_session_id"
    )

    if current_session_id != previous_session_id:

        st.session_state.cm_chat_pending_question = None
        st.session_state.cm_chat_processing = False
        st.session_state.cm_chat_error = None
        st.session_state.cm_chat_session_id = (
            current_session_id
        )


# ==========================================================
# FORMATTING HELPERS
# ==========================================================

def safe_text(value: Any) -> str:
    """Mengamankan teks sebelum dimasukkan ke HTML."""

    if value is None:
        return ""

    return escape(str(value), quote=True)


def format_duration(value: Any) -> str:
    """Memformat waktu pemrosesan."""

    try:
        return f"{float(value):.2f} detik"

    except (TypeError, ValueError):
        return "Tidak tersedia"


def format_score(value: Any) -> str:
    """Memformat similarity score."""

    try:
        return f"{float(value):.3f}"

    except (TypeError, ValueError):
        return "Tidak tersedia"


def get_source_metadata(
    source: Dict[str, Any],
) -> Dict[str, Any]:
    """Mengambil metadata sumber secara aman."""

    metadata = source.get("metadata", {})

    if isinstance(metadata, dict):
        return metadata

    return {}


# ==========================================================
# PAGE HEADER
# ==========================================================


def render_chat_header() -> None:
    """Merender header halaman percakapan."""

    st.html(
        """
        <div class="cm-page-header">
            <div class="cm-page-eyebrow">
                CAREMATE HEALTH ASSISTANT
            </div>
            <h1 class="cm-page-title">
                Asisten Kesehatan
            </h1>
            <p class="cm-page-description">
                Informasi kesehatan berbasis pengetahuan,
                dengan pendekatan yang aman dan bertanggung jawab.
            </p>
        </div>
        """
    )

    st.divider()



# ==========================================================
# WELCOME SCREEN
# ==========================================================


def render_welcome_screen() -> None:
    """Menampilkan welcome screen sebelum percakapan."""

    st.html(
        """
        <div class="cm-welcome">
            <div class="cm-welcome-icon" aria-hidden="true"></div>

            <h2 class="cm-welcome-title">
                Halo, ada yang bisa dibantu?
            </h2>

            <p class="cm-welcome-description">
                Saya CareMate, asisten AI yang membantu
                Anda memahami informasi kesehatan sehari-hari
                berdasarkan sumber pengetahuan yang tersedia.
            </p>
        </div>
        """
    )

    render_suggested_questions()



# ==========================================================
# SUGGESTED QUESTIONS
# ==========================================================

def queue_question(question: str) -> None:
    """Memasukkan pertanyaan ke antrean pemrosesan."""

    if st.session_state.cm_chat_processing:
        return

    st.session_state.cm_chat_pending_question = question
    st.session_state.cm_chat_error = None


def render_suggested_questions() -> None:
    """Menampilkan rekomendasi pertanyaan."""

    st.markdown(
        "##### Mulai dengan topik berikut"
    )

    for row_index in range(
        0,
        len(SUGGESTED_QUESTIONS),
        2,
    ):

        columns = st.columns(2, gap="medium")

        items = SUGGESTED_QUESTIONS[
            row_index:row_index + 2
        ]

        for column, item in zip(columns, items):

            with column:

                with st.container(border=True):

                    st.markdown(
                        f"**{item['title']}**"
                    )

                    st.caption(
                        item["description"]
                    )

                    st.button(
                        "Mulai percakapan",
                        icon=item["icon"],
                        key=(
                            "cm_suggestion_"
                            f"{row_index}_"
                            f"{item['title']}"
                        ),
                        use_container_width=True,
                        disabled=st.session_state[
                            "cm_chat_processing"
                        ],
                        on_click=queue_question,
                        args=(item["question"],),
                    )


# ==========================================================
# SOURCE CITATIONS
# ==========================================================

def render_source_item(
    source: Dict[str, Any],
    index: int,
) -> None:
    """Merender satu sumber referensi."""

    metadata = get_source_metadata(source)

    title = (
        source.get("title")
        or metadata.get("title")
        or source.get("filename")
        or metadata.get("filename")
        or f"Sumber {index}"
    )

    filename = (
        source.get("filename")
        or metadata.get("filename")
        or ""
    )

    page = source.get(
        "page",
        metadata.get("page"),
    )

    score = source.get(
        "score",
        source.get("similarity_score"),
    )

    content = (
        source.get("content")
        or source.get("page_content")
        or source.get("excerpt")
        or source.get("snippet")
        or ""
    )

    details = []

    if filename:
        details.append(safe_text(filename))

    if page is not None:
        details.append(
            f"Halaman {safe_text(page)}"
        )

    if score is not None:
        details.append(
            f"Similarity: {format_score(score)}"
        )

    details_text = " · ".join(details)

    st.markdown(
        f"""
        <div class="cm-source-card">
            <div class="cm-source-title">
                [DOKUMEN {index}] {safe_text(title)}
            </div>
            <div class="cm-source-meta">
                {details_text}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if content:

        preview = str(content)

        if len(preview) > 500:
            preview = preview[:500] + "..."

        st.caption(preview)


def render_sources(
    sources: List[Dict[str, Any]],
) -> None:
    """Menampilkan sumber knowledge base."""

    if not sources:
        return

    # Pertahankan ID backend; posisi asli hanya untuk data lama.
    indexed_sources = {}
    for position, source in enumerate(sources, start=1):
        if not isinstance(source, dict):
            continue
        raw_id = source.get("citation_id", position)
        if isinstance(raw_id, bool) or not str(raw_id).isdigit():
            continue
        citation_id = int(raw_id)
        if citation_id <= 0:
            continue
        indexed_sources.setdefault(citation_id, source)

    if not indexed_sources:
        return

    with st.expander(
        f"Sumber referensi ({len(indexed_sources)})",
        expanded=False,
        icon=":material/menu_book:",
    ):
        st.caption(
            "Dokumen yang ditemukan melalui semantic retrieval "
            "pada knowledge base. Nomor mengikuti ID sitasi RAG."
        )

        for citation_id, source in sorted(indexed_sources.items()):
            render_source_item(source, citation_id)


# ==========================================================
# MEDICAL SAFETY
# ==========================================================

def render_safety_status(
    metadata: Dict[str, Any],
) -> None:
    """Menampilkan status medical safety."""

    if not metadata:
        return

    blocked = metadata.get("blocked", False)

    safety_checked = metadata.get(
        "safety_checked",
        False,
    )

    safety_stage = metadata.get(
        "safety_stage",
        "",
    )

    if blocked:

        st.warning(
            "Respons dibatasi oleh mekanisme "
            "keselamatan medis CareMate.",
            icon=":material/shield:",
        )

        if safety_stage:
            st.caption(
                f"Tahap pemeriksaan: {safety_stage}"
            )

        return

    if safety_checked:

        st.caption(
            ":material/verified_user: "
            "Pemeriksaan keselamatan medis telah dilakukan."
        )


# ==========================================================
# RESPONSE METADATA
# ==========================================================

def render_response_metadata(
    metadata: Dict[str, Any],
) -> None:
    """Menampilkan detail teknis respons RAG."""

    if not metadata:
        return

    if not st.session_state.get(
        "cm_chat_show_details",
        False,
    ):
        return

    with st.expander(
        "Detail pemrosesan AI",
        expanded=False,
        icon=":material/analytics:",
    ):

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Retrieved chunks",
                metadata.get(
                    "retrieved_chunks",
                    0,
                ),
            )

        with col2:

            st.metric(
                "Best similarity",
                format_score(
                    metadata.get("best_score")
                ),
            )

        with col3:

            st.metric(
                "Processing time",
                format_duration(
                    metadata.get("total_time")
                ),
            )

        st.divider()

        st.markdown(
            f"**Model:** "
            f"{metadata.get('model', 'Tidak tersedia')}"
        )

        st.markdown(
            "**Knowledge context:** "
            + (
                "Tersedia"
                if metadata.get("has_context")
                else "Tidak tersedia"
            )
        )

        st.markdown(
            "**Fallback response:** "
            + (
                "Ya"
                if metadata.get("used_fallback")
                else "Tidak"
            )
        )

        st.markdown(
            "**Memory digunakan:** "
            + (
                "Ya"
                if metadata.get("memory_used")
                else "Tidak"
            )
        )

        st.markdown(
            "**Memory disimpan:** "
            + (
                "Ya"
                if metadata.get("memory_saved")
                else "Tidak"
            )
        )

        st.markdown(
            "**Safety checked:** "
            + (
                "Ya"
                if metadata.get("safety_checked")
                else "Tidak"
            )
        )

        st.markdown(
            "**Retrieval time:** "
            + format_duration(
                metadata.get("retrieval_time")
            )
        )

        st.markdown(
            "**Generation time:** "
            + format_duration(
                metadata.get("generation_time")
            )
        )


# ==========================================================
# CHAT MESSAGES
# ==========================================================

def render_user_message(
    message: Dict[str, Any],
) -> None:
    """Menampilkan pesan pengguna."""

    with st.chat_message(
        "user",
        avatar=":material/person:",
    ):

        st.markdown(
            str(message.get("content", "")),
            unsafe_allow_html=False,
        )


def render_assistant_message(
    message: Dict[str, Any],
) -> None:
    """Menampilkan jawaban CareMate."""

    content = message.get("content", "")

    sources = message.get("sources", [])

    metadata = message.get("metadata", {})

    disclaimer = message.get("disclaimer", "")

    if not isinstance(metadata, dict):
        metadata = {}

    if not isinstance(sources, list):
        sources = []

    with st.chat_message(
        "assistant",
        avatar=":material/health_and_safety:",
    ):

        st.markdown(
            str(content),
            unsafe_allow_html=False,
        )

        render_safety_status(metadata)

        render_sources(sources)

        render_response_metadata(metadata)

        if disclaimer:

            st.markdown(
                f"""
                <div class="cm-disclaimer">
                    {safe_text(disclaimer)}
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_chat_history(
    history: List[Dict[str, Any]],
) -> None:
    """Merender seluruh riwayat percakapan."""

    for message in history:

        if not isinstance(message, dict):
            continue

        role = message.get("role")

        if role == "user":

            render_user_message(message)

        elif role == "assistant":

            render_assistant_message(message)


# ==========================================================
# CHAT PREFERENCES
# ==========================================================

def render_chat_preferences(
    chat_service: "ChatService",
) -> None:
    """Menampilkan pengaturan tambahan percakapan."""

    memory_info = chat_service.get_memory_info()

    memory_enabled = bool(
        memory_info.get("enabled", False)
    )

    with st.expander(
        "Pengaturan percakapan",
        expanded=False,
        icon=":material/tune:",
    ):

        st.toggle(
            "Tampilkan detail pemrosesan AI",
            key="cm_chat_show_details",
            help=(
                "Menampilkan informasi model, "
                "retrieval, similarity score, "
                "dan waktu pemrosesan."
            ),
        )

        st.toggle(
            "Izinkan penyimpanan pesan ke memory",
            key="cm_chat_remember_message",
            disabled=not memory_enabled,
            help=(
                "Hanya berlaku jika conversation memory "
                "diaktifkan melalui sidebar."
            ),
        )

        if not memory_enabled:

            st.caption(
                "Conversation memory sedang nonaktif. "
                "Anda dapat mengaktifkannya melalui sidebar."
            )

        else:

            st.caption(
                "Memory percakapan aktif sesuai "
                "persetujuan pengguna."
            )

        st.caption(
            "Riwayat percakapan dalam sesi berbeda "
            "dengan fitur conversation memory."
        )


# ==========================================================
# ERROR HANDLING
# ==========================================================

def render_chat_error() -> None:
    """Menampilkan kegagalan pemrosesan."""

    error = st.session_state.get(
        "cm_chat_error"
    )

    if not error:
        return

    st.error(
        error.get(
            "message",
            "Terjadi kesalahan saat memproses pertanyaan.",
        ),
        icon=":material/error:",
    )

    col1, col2 = st.columns(2)

    with col1:

        if error.get("question"):

            st.button(
                "Coba lagi",
                key="cm_chat_retry",
                icon=":material/refresh:",
                on_click=queue_question,
                args=(error["question"],),
            )

    with col2:

        if st.button(
            "Tutup",
            key="cm_chat_dismiss_error",
        ):

            st.session_state.cm_chat_error = None

            st.rerun()


# ==========================================================
# QUESTION PROCESSING
# ==========================================================

def process_question(
    chat_service: "ChatService",
    question: str,
) -> None:
    """Memproses pertanyaan menggunakan Chat Service."""

    if not isinstance(question, str):
        return

    question = question.strip()

    if not question:
        return

    if len(question) > MAX_QUESTION_LENGTH:

        st.session_state.cm_chat_error = {
            "message": (
                "Pertanyaan terlalu panjang. "
                f"Maksimal {MAX_QUESTION_LENGTH} karakter."
            ),
            "question": None,
        }

        return

    if st.session_state.cm_chat_processing:
        return

    st.session_state.cm_chat_processing = True
    st.session_state.cm_chat_error = None

    try:

        memory_info = (
            chat_service.get_memory_info()
        )

        memory_enabled = bool(
            memory_info.get("enabled", False)
        )

        remember = (
            memory_enabled
            and st.session_state.get(
                "cm_chat_remember_message",
                True,
            )
        )

        with st.chat_message(
            "user",
            avatar=":material/person:",
        ):

            st.markdown(
                question,
                unsafe_allow_html=False,
            )

        with st.chat_message(
            "assistant",
            avatar=":material/health_and_safety:",
        ):

            with st.spinner(
                "CareMate sedang mencari dan "
                "memproses informasi..."
            ):

                response = chat_service.send_message(
                    question,
                    remember=remember,
                )

        if not response.success:

            st.session_state.cm_chat_error = {
                "message": (
                    "CareMate belum dapat memproses "
                    "pertanyaan Anda. Silakan coba kembali."
                ),
                "question": question,
            }

    except Exception:

        st.session_state.cm_chat_error = {
            "message": (
                "Terjadi gangguan pada layanan CareMate. "
                "Silakan coba kembali."
            ),
            "question": question,
        }

    finally:

        st.session_state.cm_chat_processing = False
        st.session_state.cm_chat_pending_question = None


# ==========================================================
# CHAT INPUT
# ==========================================================

def render_chat_input() -> None:
    """Merender input utama percakapan."""

    question = st.chat_input(
        "Tanyakan informasi kesehatan...",
        key="cm_chat_input",
        max_chars=MAX_QUESTION_LENGTH,
        disabled=st.session_state[
            "cm_chat_processing"
        ],
    )

    if question:

        queue_question(question)


# ==========================================================
# FOOTER
# ==========================================================

def render_chat_footer() -> None:
    """Menampilkan disclaimer utama."""

    st.markdown(
        f"""
        <div class="cm-footer">
            <div class="cm-disclaimer">
                {safe_text(MEDICAL_DISCLAIMER)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==========================================================
# MAIN CHAT PAGE
# ==========================================================

def render_chat_page(
    chat_service: "ChatService",
) -> None:
    """Entry point halaman percakapan CareMate."""

    initialize_chat_state()

    synchronize_chat_session(chat_service)

    render_chat_header()

    render_chat_preferences(chat_service)

    history = chat_service.get_history()

    if history:

        render_chat_history(history)

    elif not st.session_state.get(
        "cm_chat_pending_question"
    ):

        render_welcome_screen()

    render_chat_error()

    render_chat_footer()

    render_chat_input()

    pending_question = st.session_state.get(
        "cm_chat_pending_question"
    )

    if pending_question:

        process_question(
            chat_service,
            pending_question,
        )

        st.rerun()


# ==========================================================
# COMPONENT INFORMATION
# ==========================================================

def get_chat_page_info() -> dict:
    """Mengambil informasi konfigurasi halaman chat."""

    return {
        "component": COMPONENT_NAME,
        "version": COMPONENT_VERSION,
        "framework": "Streamlit",
        "language": "Indonesian",
        "welcome_screen": True,
        "suggested_questions": len(
            SUGGESTED_QUESTIONS
        ),
        "chat_history": True,
        "source_citations": True,
        "medical_safety": True,
        "medical_disclaimer": True,
        "memory_consent": True,
        "response_metadata": True,
        "error_handling": True,
        "retry_support": True,
        "session_synchronization": True,
        "max_question_length": MAX_QUESTION_LENGTH,
        "backend": "CareMate Chat Service",
    }
