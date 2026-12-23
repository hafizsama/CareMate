
from typing import Any, Dict, Optional

import streamlit as st

from services.document_service import (
    get_document_service,
)


# ============================================================
# COMPONENT CONFIGURATION
# ============================================================

COMPONENT_NAME = "CareMate Knowledge Base"
COMPONENT_VERSION = "1.0.0"

SUPPORTED_FILE_TYPES = ["pdf", "md", "txt"]

MAX_FILE_SIZE = 10 * 1024 * 1024

PREVIEW_MAX_CHARS = 5000

STATE_PREFIX = "cm_knowledge_"


# ============================================================
# SESSION STATE
# ============================================================

def initialize_knowledge_state() -> None:
    """Inisialisasi state halaman Knowledge Base."""

    defaults = {
        "notification": None,
        "index_dirty": False,
        "index_revision": 0,
        "upload_revision": 0,
    }

    for key, value in defaults.items():

        state_key = STATE_PREFIX + key

        if state_key not in st.session_state:

            st.session_state[state_key] = value


def set_notification(
    message: str,
    level: str = "success",
) -> None:
    """Menyimpan notifikasi untuk ditampilkan setelah rerun."""

    st.session_state[
        STATE_PREFIX + "notification"
    ] = {
        "message": message,
        "level": level,
    }


def render_notification() -> None:
    """Menampilkan notifikasi yang tersimpan."""

    notification = st.session_state.pop(
        STATE_PREFIX + "notification",
        None,
    )

    if not notification:
        return

    level = notification.get("level", "info")

    message = notification.get("message", "")

    handlers = {
        "success": st.success,
        "error": st.error,
        "warning": st.warning,
        "info": st.info,
    }

    handler = handlers.get(level, st.info)

    handler(message)


def mark_index_dirty() -> None:
    """Menandai bahwa dokumen telah mengalami perubahan."""

    st.session_state[
        STATE_PREFIX + "index_dirty"
    ] = True


def mark_index_rebuilt() -> None:
    """Menandai keberhasilan rebuild vector store."""

    st.session_state[
        STATE_PREFIX + "index_dirty"
    ] = False

    st.session_state[
        STATE_PREFIX + "index_revision"
    ] += 1


# ============================================================
# FORMATTING UTILITIES
# ============================================================

def format_file_size(size_bytes: int) -> str:
    """Mengubah ukuran file menjadi format yang mudah dibaca."""

    if size_bytes < 1024:

        return f"{size_bytes} B"

    if size_bytes < 1024 * 1024:

        return f"{size_bytes / 1024:.2f} KB"

    return f"{size_bytes / (1024 * 1024):.2f} MB"


def format_file_type(file_type: str) -> str:
    """Mengubah ekstensi menjadi label format dokumen."""

    labels = {
        ".md": "Markdown",
        ".txt": "Text",
        ".pdf": "PDF",
    }

    return labels.get(
        file_type.lower(),
        file_type.upper(),
    )


def format_modified_date(value: str) -> str:
    """Menampilkan tanggal modifikasi secara ringkas."""

    if not value:
        return "-"

    return str(value).replace("T", " ")[:19]


# ============================================================
# PAGE HEADER
# ============================================================




def render_page_header() -> None:
    """Merender header halaman Knowledge Base."""

    st.html(
        """
        <div class="cm-page-header">
            <div class="cm-page-eyebrow">
                KNOWLEDGE MANAGEMENT
            </div>
            <h1 class="cm-page-title">
                Knowledge Base
            </h1>
            <p class="cm-page-description">
                Kelola dan tinjau sumber pengetahuan
                kesehatan yang digunakan CareMate
                dalam menghasilkan respons berbasis RAG.
            </p>
        </div>
        """
    )

    st.divider()





# ============================================================
# KNOWLEDGE BASE STATISTICS
# ============================================================

def render_statistics(service: Any) -> None:
    """Menampilkan statistik dokumen secara responsif."""

    statistics = service.get_statistics()
    vector_info = service.get_vector_store_info()

    total_documents = statistics.get(
        "total_documents", 0
    )

    additional_documents = statistics.get(
        "additional_documents", 0
    )

    total_size = statistics.get(
        "total_size_bytes", 0
    )

    total_vectors = vector_info.get(
        "total_vectors", 0
    )

    st.html(
        f"""
        <div class="cm-kb-stat-grid">

            <div class="cm-kb-stat-card">
                <div class="cm-kb-stat-label">
                    Total Dokumen
                </div>
                <div class="cm-kb-stat-value">
                    {int(total_documents)}
                </div>
            </div>

            <div class="cm-kb-stat-card">
                <div class="cm-kb-stat-label">
                    Dokumen Tambahan
                </div>
                <div class="cm-kb-stat-value">
                    {int(additional_documents)}
                </div>
            </div>

            <div class="cm-kb-stat-card">
                <div class="cm-kb-stat-label">
                    Indexed Vectors
                </div>
                <div class="cm-kb-stat-value">
                    {int(total_vectors)}
                </div>
            </div>

            <div class="cm-kb-stat-card">
                <div class="cm-kb-stat-label">
                    Penyimpanan
                </div>
                <div class="cm-kb-stat-value">
                    {format_file_size(total_size)}
                </div>
            </div>

        </div>
        """
    )

    st.caption(
        "Statistik dokumen dan indeks pengetahuan CareMate."
    )


# ============================================================
# INDEX STATUS
# ============================================================

def render_index_status(service: Any) -> None:
    """Menampilkan status ketersediaan vector store."""

    vector_info = service.get_vector_store_info()

    index_dirty = st.session_state.get(
        STATE_PREFIX + "index_dirty",
        False,
    )

    if index_dirty:

        st.warning(
            "Terdapat perubahan dokumen pada sesi ini. "
            "Lakukan rebuild Knowledge Base agar indeks "
            "dapat diperbarui."
        )

    elif not vector_info.get("available", False):

        st.warning(
            "Vector Store belum tersedia. "
            "Silakan lakukan rebuild Knowledge Base."
        )

    else:

        st.caption(
            "Vector Store tersedia. "
            "FAISS dapat digunakan untuk pencarian semantik."
        )


# ============================================================
# DOCUMENT PREVIEW
# ============================================================

def render_document_preview(
    service: Any,
    document: Any,
) -> None:
    """Menampilkan isi dokumen secara aman."""

    try:

        preview = service.preview_document(
            document.filename,
            is_builtin=document.is_builtin,
            max_chars=PREVIEW_MAX_CHARS,
        )

        st.markdown("**Isi dokumen**")

        st.text(
            preview.get(
                "content",
                "Tidak ada konten.",
            )
        )

        if preview.get("is_truncated", False):

            st.caption(
                f"Preview dibatasi hingga "
                f"{PREVIEW_MAX_CHARS:,} karakter."
            )

        col1, col2 = st.columns(2)

        with col1:

            st.caption(
                "Total karakter: "
                f"{preview.get('total_characters', 0):,}"
            )

        with col2:

            st.caption(
                "Halaman terbaca: "
                f"{preview.get('total_loaded_pages', 0)}"
            )

    except Exception:

        st.error(
            "Dokumen tidak dapat ditampilkan. "
            "Silakan periksa kembali file tersebut."
        )


# ============================================================
# DOCUMENT DELETION
# ============================================================

def render_delete_document(
    service: Any,
    document: Any,
    widget_key: str,
) -> None:
    """Menghapus dokumen tambahan dengan konfirmasi."""

    if document.is_builtin:

        st.caption(
            "Dokumen bawaan dilindungi "
            "dan tidak dapat dihapus."
        )

        return

    st.divider()

    st.markdown("**Hapus dokumen**")

    confirmed = st.checkbox(
        "Saya memahami bahwa dokumen ini akan dihapus.",
        key=f"{widget_key}_delete_confirm",
    )

    if st.button(
        "Hapus dokumen",
        key=f"{widget_key}_delete_button",
        disabled=not confirmed,
        use_container_width=True,
    ):

        try:

            result = service.delete_document(
                document.filename,
                confirmed=confirmed,
            )

            if result.success:

                mark_index_dirty()

                set_notification(
                    result.message,
                    "success",
                )

                st.rerun()

            else:

                st.error(result.message)

        except Exception:

            st.error(
                "Terjadi kesalahan saat menghapus dokumen."
            )


# ============================================================
# DOCUMENT CARD
# ============================================================

def render_document_card(
    service: Any,
    document: Any,
) -> None:
    """Menampilkan informasi satu dokumen."""

    origin = (
        "builtin"
        if document.is_builtin
        else "additional"
    )

    widget_key = (
        f"{STATE_PREFIX}"
        f"{origin}_{document.checksum}_{document.filename}"
    )

    origin_label = (
        "Dokumen bawaan"
        if document.is_builtin
        else "Dokumen tambahan"
    )

    with st.container(border=True):

        st.subheader(document.title)

        st.caption(document.filename)

        col1, col2, col3 = st.columns(3)

        with col1:

            st.caption("Format")

            st.write(
                format_file_type(document.file_type)
            )

        with col2:

            st.caption("Ukuran")

            st.write(
                format_file_size(document.size_bytes)
            )

        with col3:

            st.caption("Sumber")

            st.write(origin_label)

        with st.expander(
            "Lihat detail dan preview",
            expanded=False,
        ):

            st.caption(
                "Terakhir diperbarui: "
                f"{format_modified_date(document.modified_at)}"
            )

            st.caption(
                f"Kategori: {document.category}"
            )

            render_document_preview(
                service,
                document,
            )

            render_delete_document(
                service,
                document,
                widget_key,
            )


# ============================================================
# DOCUMENT FILTERING
# ============================================================

def filter_documents(
    documents: list,
    search_query: str,
    category: str,
    file_type: str,
) -> list:
    """Memfilter dokumen berdasarkan pencarian dan kategori."""

    filtered = []

    query = search_query.strip().lower()

    for document in documents:

        searchable_text = (
            f"{document.filename} "
            f"{document.title} "
            f"{document.category}"
        ).lower()

        if query and query not in searchable_text:

            continue

        if (
            category == "Dokumen bawaan"
            and not document.is_builtin
        ):

            continue

        if (
            category == "Dokumen tambahan"
            and document.is_builtin
        ):

            continue

        if (
            file_type != "Semua format"
            and document.file_type.lower() != file_type
        ):

            continue

        filtered.append(document)

    return filtered


# ============================================================
# DOCUMENT LIBRARY TAB
# ============================================================

def render_document_library(service: Any) -> None:
    """Merender daftar seluruh dokumen."""

    st.subheader("Pustaka Dokumen")

    st.caption(
        "Telusuri sumber pengetahuan yang tersedia "
        "di dalam CareMate."
    )

    documents = service.list_documents()

    search_query = st.text_input(
        "Cari dokumen",
        placeholder="Cari judul atau nama dokumen...",
        key=STATE_PREFIX + "search",
    )

    col1, col2 = st.columns(2)

    with col1:

        category = st.selectbox(
            "Sumber dokumen",
            [
                "Semua dokumen",
                "Dokumen bawaan",
                "Dokumen tambahan",
            ],
            key=STATE_PREFIX + "category",
        )

    with col2:

        file_type = st.selectbox(
            "Format dokumen",
            [
                "Semua format",
                ".md",
                ".txt",
                ".pdf",
            ],
            key=STATE_PREFIX + "file_type",
        )

    filtered_documents = filter_documents(
        documents,
        search_query,
        category,
        file_type,
    )

    st.caption(
        f"Menampilkan {len(filtered_documents)} "
        f"dari {len(documents)} dokumen."
    )

    if not filtered_documents:

        st.info(
            "Tidak ada dokumen yang sesuai "
            "dengan pencarian atau filter."
        )

        return

    for document in filtered_documents:

        render_document_card(
            service,
            document,
        )


# ============================================================
# DOCUMENT IMPORT
# ============================================================

def render_import_guidelines() -> None:
    """Menampilkan ketentuan impor dokumen."""

    with st.expander(
        "Panduan impor dokumen",
        expanded=False,
    ):

        st.markdown(
            """
            - Gunakan sumber kesehatan yang tepercaya.
            - Format yang didukung: PDF, Markdown, dan TXT.
            - Ukuran maksimal setiap file adalah 10 MB.
            - Dokumen harus memiliki konten yang dapat dibaca.
            - PDF hasil scan tanpa teks mungkin tidak terbaca.
            - Dokumen duplikat akan ditolak.
            - Hindari data pribadi dan rekam medis pasien.
            - Lakukan rebuild setelah mengimpor dokumen.
            """
        )


def render_import_document(service: Any) -> None:
    """Merender antarmuka impor dokumen."""

    st.subheader("Impor Dokumen")

    st.caption(
        "Tambahkan referensi kesehatan untuk "
        "memperluas sumber pengetahuan CareMate."
    )

    st.info(
        "Pastikan dokumen berasal dari sumber "
        "yang dapat dipercaya dan tidak mengandung "
        "informasi kesehatan pribadi."
    )

    render_import_guidelines()

    upload_revision = st.session_state.get(
        STATE_PREFIX + "upload_revision",
        0,
    )

    uploaded_file = st.file_uploader(
        "Pilih dokumen",
        type=SUPPORTED_FILE_TYPES,
        accept_multiple_files=False,
        key=(
            STATE_PREFIX
            + f"uploader_{upload_revision}"
        ),
        help="Format PDF, MD, TXT. Maksimal 10 MB.",
    )

    if uploaded_file is None:

        return

    filename = uploaded_file.name

    content = uploaded_file.getvalue()

    if len(content) > MAX_FILE_SIZE:

        st.error(
            "Ukuran dokumen melebihi batas 10 MB."
        )

        return

    with st.container(border=True):

        st.markdown("**Informasi file**")

        st.write(filename)

        st.caption(
            f"Ukuran: {format_file_size(len(content))}"
        )

    try:

        validation = service.validate_document(
            filename,
            content,
        )

    except Exception:

        st.error(
            "Terjadi kesalahan saat memvalidasi dokumen."
        )

        return

    if not validation.success:

        st.error(validation.message)

        return

    st.success(
        "Dokumen lolos validasi awal."
    )

    st.caption(
        "Validasi file tidak menjamin "
        "keakuratan informasi medis di dalamnya."
    )

    try:

        duplicate = service.find_duplicate(content)

        if duplicate:

            st.warning(
                "Dokumen dengan konten yang sama "
                "sudah tersedia."
            )

            st.text(str(duplicate))

            return

    except Exception:

        st.error(
            "Pemeriksaan duplikasi tidak dapat dilakukan."
        )

        return

    approved = st.checkbox(
        "Saya telah meninjau sumber dokumen dan "
        "menyetujui penambahannya ke Knowledge Base.",
        key=(
            STATE_PREFIX
            + f"import_approval_{upload_revision}"
        ),
    )

    if st.button(
        "Impor ke Knowledge Base",
        type="primary",
        disabled=not approved,
        use_container_width=True,
        key=STATE_PREFIX + "import_button",
    ):

        try:

            with st.spinner(
                "Sedang mengimpor dokumen..."
            ):

                result = service.import_document(
                    filename,
                    content,
                    approved=approved,
                )

            if result.success:

                mark_index_dirty()

                st.session_state[
                    STATE_PREFIX + "upload_revision"
                ] += 1

                set_notification(
                    result.message
                    + " Lakukan rebuild Knowledge Base.",
                    "success",
                )

                st.rerun()

            else:

                st.error(result.message)

        except Exception:

            st.error(
                "Terjadi kesalahan saat mengimpor dokumen."
            )


# ============================================================
# VECTOR STORE INFORMATION
# ============================================================

def render_vector_store_information(
    service: Any,
) -> None:
    """Menampilkan informasi teknis FAISS Vector Store."""

    st.subheader("Vector Store")

    st.caption(
        "Informasi penyimpanan embedding "
        "dan pencarian semantik CareMate."
    )

    info = service.get_vector_store_info()

    if not info.get("available", False):

        st.warning(
            "Vector Store belum tersedia."
        )

        return

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:

            st.caption("Vector engine")

            st.write(
                info.get("engine", "-")
            )

            st.caption("Index type")

            st.write(
                info.get("index_type", "-")
            )

            st.caption("Similarity metric")

            st.write(
                info.get("similarity_metric", "-")
            )

        with col2:

            st.caption("Embedding model")

            st.write(
                info.get("embedding_model", "-")
            )

            st.caption("Embedding dimension")

            st.write(
                info.get("dimension", 0)
            )

            st.caption("Total indexed vectors")

            st.write(
                info.get("total_vectors", 0)
            )

    st.caption(
        "Vector Store menyimpan representasi numerik "
        "dari potongan dokumen untuk mendukung "
        "Retrieval-Augmented Generation."
    )


# ============================================================
# KNOWLEDGE BASE REBUILD
# ============================================================

def render_rebuild_knowledge_base(
    service: Any,
) -> None:
    """Merender kontrol pembangunan ulang vector store."""

    st.divider()

    st.subheader("Rebuild Knowledge Base")

    st.write(
        "Bangun ulang indeks pengetahuan agar perubahan "
        "dokumen dapat digunakan dalam pencarian RAG."
    )

    with st.expander(
        "Apa yang terjadi saat rebuild?",
        expanded=False,
    ):

        st.markdown(
            """
            1. Memuat dokumen Knowledge Base.
            2. Memproses dan membagi dokumen menjadi chunks.
            3. Menghasilkan embedding menggunakan Gemini.
            4. Membangun ulang FAISS Index.
            5. Menyimpan indeks dan metadata dokumen.
            """
        )

    st.warning(
        "Proses rebuild menggunakan layanan embedding "
        "dan dapat memerlukan waktu serta kuota API."
    )

    revision = st.session_state.get(
        STATE_PREFIX + "index_revision",
        0,
    )

    confirmed = st.checkbox(
        "Saya menyetujui pembangunan ulang "
        "indeks Knowledge Base.",
        key=(
            STATE_PREFIX
            + f"rebuild_confirmation_{revision}"
        ),
    )

    if st.button(
        "Rebuild Knowledge Base",
        type="primary",
        disabled=not confirmed,
        use_container_width=True,
        key=STATE_PREFIX + "rebuild_button",
    ):

        try:

            with st.spinner(
                "Memproses dokumen dan membangun "
                "ulang FAISS Vector Store..."
            ):

                result = service.rebuild_knowledge_base(
                    confirmed=confirmed,
                )

            if result.success:

                mark_index_rebuilt()

                set_notification(
                    result.message,
                    "success",
                )

                st.rerun()

            else:

                st.error(result.message)

        except Exception:

            st.error(
                "Rebuild Knowledge Base gagal. "
                "Periksa koneksi internet, konfigurasi "
                "API, dan ketersediaan layanan embedding."
            )


# ============================================================
# VECTOR STORE TAB
# ============================================================

def render_vector_store_tab(service: Any) -> None:
    """Merender halaman pengelolaan vector store."""

    render_vector_store_information(service)

    render_rebuild_knowledge_base(service)


# ============================================================
# PAGE FOOTER
# ============================================================

def render_knowledge_footer() -> None:
    """Merender footer halaman Knowledge Base."""

    st.divider()

    st.markdown(
        """
        <div class="cm-disclaimer">
            <strong>Informasi penting</strong><br>
            Knowledge Base CareMate digunakan untuk
            mendukung edukasi kesehatan. Ketersediaan
            dokumen dan sumber referensi tidak menjamin
            seluruh respons AI selalu akurat dan tidak
            menggantikan konsultasi tenaga kesehatan.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(
        "CareMate Knowledge Management · "
        "Retrieval-Augmented Generation"
    )


# ============================================================
# MAIN PAGE RENDERER
# ============================================================

def render_knowledge_page(
    document_service: Optional[Any] = None,
    *,
    allow_management: bool = False,
) -> None:
    """Merender seluruh halaman Knowledge Base CareMate.

    Pengelolaan dokumen dinonaktifkan secara default.
    Aktifkan hanya pada lingkungan lokal tepercaya
    atau setelah otorisasi administrator diterapkan.
    """

    initialize_knowledge_state()

    render_page_header()

    render_notification()

    try:

        service = (
            document_service
            if document_service is not None
            else get_document_service()
        )

        render_statistics(service)

        render_index_status(service)

        st.divider()

        if allow_management:

            library_tab, import_tab, vector_tab = st.tabs(
                [
                    "Pustaka Dokumen",
                    "Impor Dokumen",
                    "Vector Store",
                ]
            )

            with library_tab:

                render_document_library(service)

            with import_tab:

                render_import_document(service)

            with vector_tab:

                render_vector_store_tab(service)

        else:

            st.caption(
                "Mode baca. Pengelolaan dokumen "
                "hanya tersedia untuk pengelola."
            )

            library_tab, vector_tab = st.tabs(
                [
                    "Pustaka Dokumen",
                    "Vector Store",
                ]
            )

            with library_tab:

                render_readonly_library(service)

            with vector_tab:

                render_vector_store_information(service)

        render_knowledge_footer()

    except Exception:

        st.error(
            "Halaman Knowledge Base tidak dapat dimuat. "
            "Silakan periksa konfigurasi Document Service."
        )

        if st.button(
            "Coba lagi",
            key=STATE_PREFIX + "retry_page",
        ):

            st.rerun()


# ============================================================
# READ-ONLY DOCUMENT LIBRARY
# ============================================================

def render_readonly_library(service: Any) -> None:
    """Menampilkan dokumen bawaan tanpa kontrol perubahan."""

    st.subheader("Pustaka Dokumen")

    documents = [
        document
        for document in service.list_documents()
        if document.is_builtin
    ]

    query = st.text_input(
        "Cari dokumen",
        placeholder="Cari sumber pengetahuan...",
        key=STATE_PREFIX + "readonly_search",
    )

    filtered = filter_documents(
        documents,
        query,
        "Dokumen bawaan",
        "Semua format",
    )

    st.caption(
        f"Menampilkan {len(filtered)} dokumen bawaan."
    )

    if not filtered:

        st.info(
            "Tidak ada dokumen yang sesuai."
        )

    for document in filtered:

        with st.container(border=True):

            st.subheader(document.title)

            st.caption(
                f"{document.filename} · "
                f"{format_file_type(document.file_type)} · "
                f"{format_file_size(document.size_bytes)}"
            )

            with st.expander("Lihat preview"):

                render_document_preview(
                    service,
                    document,
                )


# ============================================================
# COMPONENT INFORMATION
# ============================================================

def get_knowledge_page_info() -> Dict[str, Any]:
    """Mengambil informasi konfigurasi Knowledge Base UI."""

    return {
        "component": COMPONENT_NAME,
        "version": COMPONENT_VERSION,
        "framework": "Streamlit",
        "language": "Indonesian",
        "document_statistics": True,
        "document_library": True,
        "document_search": True,
        "document_filter": True,
        "document_preview": True,
        "document_import": True,
        "document_validation": True,
        "duplicate_detection": True,
        "import_approval": True,
        "builtin_protection": True,
        "document_deletion": True,
        "deletion_confirmation": True,
        "vector_store_information": True,
        "knowledge_base_rebuild": True,
        "rebuild_confirmation": True,
        "index_dirty_tracking": True,
        "index_revision_tracking": True,
        "readonly_default": True,
        "error_handling": True,
        "supported_file_types": SUPPORTED_FILE_TYPES.copy(),
        "max_file_size_mb": 10,
        "preview_max_chars": PREVIEW_MAX_CHARS,
        "backend": "CareMate Document Service",
    }
