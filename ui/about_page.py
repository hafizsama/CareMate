
"""
CareMate - About Page Interface

Halaman informasi aplikasi, arsitektur sistem,
teknologi, keamanan medis, dan privasi.
"""

from html import escape
from typing import Any, Dict
from importlib.metadata import version, PackageNotFoundError

import streamlit as st

import config

from ui.theme import get_theme_info


# ============================================================
# COMPONENT CONFIGURATION
# ============================================================

COMPONENT_NAME = "CareMate About Page"
COMPONENT_VERSION = "1.0.0"

APP_NAME = "CareMate"
APP_TAGLINE = "AI-Powered Health Information Assistant"

DEFAULT_DISCLAIMER = (
    "CareMate menyediakan informasi kesehatan untuk "
    "tujuan edukasi dan bukan pengganti diagnosis, "
    "pengobatan, atau konsultasi dengan tenaga medis."
)


# ============================================================
# APPLICATION FEATURES
# ============================================================

CORE_FEATURES = [
    {
        "title": "AI Health Assistant",
        "description": (
            "Percakapan interaktif mengenai informasi "
            "kesehatan menggunakan model generatif Gemini."
        ),
    },
    {
        "title": "Retrieval-Augmented Generation",
        "description": (
            "Menggabungkan pencarian informasi dari "
            "knowledge base dengan kemampuan model AI "
            "dalam menghasilkan jawaban."
        ),
    },
    {
        "title": "Source References",
        "description": (
            "Menampilkan referensi dokumen yang digunakan "
            "sebagai konteks untuk membantu pengguna "
            "menelusuri sumber informasi."
        ),
    },
    {
        "title": "Conversation Memory",
        "description": (
            "Memanfaatkan konteks percakapan sebelumnya "
            "untuk mendukung kesinambungan interaksi "
            "sesuai pengaturan pengguna."
        ),
    },
    {
        "title": "Medical Safety",
        "description": (
            "Menerapkan pemeriksaan keamanan terhadap "
            "masukan dan keluaran untuk mengurangi "
            "risiko informasi medis yang tidak sesuai."
        ),
    },
    {
        "title": "Knowledge Base Management",
        "description": (
            "Mendukung pengelolaan dokumen, validasi "
            "berkas, deteksi duplikasi, preview, dan "
            "pembangunan ulang FAISS index."
        ),
    },
]


# ============================================================
# ARCHITECTURE CONFIGURATION
# ============================================================

ARCHITECTURE_STEPS = [
    {
        "number": "01",
        "title": "User Input",
        "description": (
            "Pengguna memasukkan pertanyaan kesehatan "
            "melalui antarmuka percakapan."
        ),
    },
    {
        "number": "02",
        "title": "Input Safety",
        "description": (
            "Medical guardrails memeriksa masukan "
            "sebelum diteruskan ke proses RAG."
        ),
    },
    {
        "number": "03",
        "title": "Context & Retrieval",
        "description": (
            "Sistem memanfaatkan konteks percakapan "
            "jika diaktifkan dan mencari dokumen relevan "
            "menggunakan semantic similarity."
        ),
    },
    {
        "number": "04",
        "title": "Context Augmentation",
        "description": (
            "Informasi hasil retrieval digunakan "
            "sebagai konteks tambahan bagi model AI."
        ),
    },
    {
        "number": "05",
        "title": "Response Generation",
        "description": (
            "Gemini menghasilkan jawaban berdasarkan "
            "pertanyaan dan konteks yang tersedia."
        ),
    },
    {
        "number": "06",
        "title": "Output Safety",
        "description": (
            "Jawaban diperiksa kembali melalui "
            "mekanisme keamanan sebelum ditampilkan."
        ),
    },
    {
        "number": "07",
        "title": "Final Response",
        "description": (
            "Pengguna menerima jawaban, referensi "
            "dokumen jika tersedia, dan disclaimer medis."
        ),
    },
]


# ============================================================
# TECHNOLOGY STACK
# ============================================================

TECHNOLOGY_STACK = [
    {
        "name": "Python",
        "category": "Programming Language",
        "description": "Bahasa pemrograman utama aplikasi.",
        "package": None,
    },
    {
        "name": "Streamlit",
        "category": "User Interface",
        "description": "Framework antarmuka aplikasi web.",
        "package": "streamlit",
    },
    {
        "name": "Google Gemini",
        "category": "Generative AI",
        "description": "Model AI untuk menghasilkan jawaban.",
        "package": None,
    },
    {
        "name": "Gemini Embedding",
        "category": "Embedding Model",
        "description": "Representasi numerik dokumen dan query.",
        "package": None,
    },
    {
        "name": "LangChain Core",
        "category": "Document Processing",
        "description": "Struktur dokumen dan pemrosesan konteks.",
        "package": "langchain-core",
    },
    {
        "name": "FAISS",
        "category": "Vector Search",
        "description": "Pencarian dokumen berbasis vektor.",
        "package": "faiss-cpu",
    },
    {
        "name": "NumPy",
        "category": "Numerical Processing",
        "description": "Pemrosesan matriks dan embedding.",
        "package": "numpy",
    },
    {
        "name": "PyPDF",
        "category": "Document Loader",
        "description": "Ekstraksi teks dari dokumen PDF.",
        "package": "pypdf",
    },
]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def safe_text(value: Any) -> str:
    """Mengamankan teks sebelum dirender sebagai HTML."""

    return escape(str(value), quote=True)


def get_package_version(package_name: str) -> str:
    """Mengambil versi package yang terpasang."""

    try:
        return version(package_name)

    except PackageNotFoundError:
        return "Tidak tersedia"


def get_public_config() -> Dict[str, Any]:
    """Mengambil konfigurasi publik tanpa informasi rahasia."""

    allowed_fields = {
        "embedding_model": "EMBEDDING_MODEL",
        "chunk_size": "CHUNK_SIZE",
        "chunk_overlap": "CHUNK_OVERLAP",
        "top_k": "TOP_K",
        "temperature": "TEMPERATURE",
        "max_output_tokens": "MAX_OUTPUT_TOKENS",
    }

    return {
        key: getattr(config, field, "Tidak tersedia")
        for key, field in allowed_fields.items()
    }


# ============================================================
# PAGE HEADER
# ============================================================


def render_page_header() -> None:
    """Merender judul halaman."""

    st.html(
        """
        <div class="cm-page-header">
            <div class="cm-page-eyebrow">
                ABOUT THE APPLICATION
            </div>
            <h1 class="cm-page-title">
                Tentang CareMate
            </h1>
            <p class="cm-page-description">
                Mengenal aplikasi, teknologi, dan prinsip
                keamanan yang mendukung CareMate.
            </p>
        </div>
        """
    )



# ============================================================
# APPLICATION OVERVIEW
# ============================================================

def render_application_overview() -> None:
    """Merender pengenalan aplikasi."""

    st.markdown(
        """
        <div class="cm-card">
            <h2 style="color:#0F766E;margin-bottom:8px;">
                CareMate
            </h2>
            <p style="color:#64748B;font-size:14px;">
                AI-Powered Health Information Assistant
            </p>
            <p>
                CareMate merupakan aplikasi asisten informasi
                kesehatan berbasis kecerdasan buatan yang
                menggunakan pendekatan Retrieval-Augmented
                Generation (RAG).
            </p>
            <p>
                Aplikasi ini dirancang untuk membantu pengguna
                memperoleh informasi kesehatan yang edukatif,
                relevan, dan mudah dipahami melalui
                antarmuka percakapan interaktif.
            </p>
            <p>
                CareMate menggabungkan model generatif Gemini,
                knowledge base kesehatan, pencarian semantik,
                conversation memory, dan medical guardrails
                dalam satu sistem terintegrasi.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.html(
        """
        <div class="cm-about-tech-grid">

            <div class="cm-about-tech-card">
                <div class="cm-about-tech-label">
                    AI Technology
                </div>
                <div class="cm-about-tech-value">
                    Gemini
                </div>
            </div>

            <div class="cm-about-tech-card">
                <div class="cm-about-tech-label">
                    AI Architecture
                </div>
                <div class="cm-about-tech-value">
                    RAG
                </div>
            </div>

            <div class="cm-about-tech-card">
                <div class="cm-about-tech-label">
                    Vector Engine
                </div>
                <div class="cm-about-tech-value">
                    FAISS
                </div>
            </div>

        </div>
        """
    )


# ============================================================
# APPLICATION OBJECTIVES
# ============================================================

def render_objectives() -> None:
    """Merender tujuan pengembangan aplikasi."""

    st.subheader("Tujuan Pengembangan")

    st.markdown(
        """
        - Mempermudah akses terhadap informasi kesehatan
          yang bersifat edukatif.
        - Mengembangkan penerapan Retrieval-Augmented
          Generation pada bidang kesehatan.
        - Meningkatkan keterlacakan informasi melalui
          referensi knowledge base.
        - Mengurangi risiko jawaban yang tidak sesuai
          melalui mekanisme medical guardrails.
        - Mendukung interaksi yang berkesinambungan
          melalui conversation memory.
        """
    )


# ============================================================
# CORE FEATURES
# ============================================================

def render_core_features() -> None:
    """Merender fitur utama aplikasi."""

    st.subheader("Fitur Utama")

    st.caption(
        "Komponen yang mendukung kemampuan CareMate."
    )

    for start in range(0, len(CORE_FEATURES), 2):

        columns = st.columns(2)

        for column, feature in zip(
            columns,
            CORE_FEATURES[start:start + 2],
        ):

            with column:

                title = safe_text(feature["title"])

                description = safe_text(
                    feature["description"]
                )

                st.markdown(
                    f"""
                    <div class="cm-card"
                         style="min-height:145px;
                                margin-bottom:12px;">
                        <h4 style="color:#0F766E;
                                   margin-top:0;">
                            {title}
                        </h4>
                        <p style="font-size:14px;
                                  margin-bottom:0;">
                            {description}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# ============================================================
# SYSTEM ARCHITECTURE
# ============================================================

def render_system_architecture() -> None:
    """Merender arsitektur pemrosesan CareMate."""

    st.subheader("Arsitektur Sistem")

    st.write(
        "CareMate menggunakan pendekatan RAG untuk "
        "menghubungkan pertanyaan pengguna dengan "
        "informasi yang tersedia pada knowledge base."
    )

    st.graphviz_chart(
        """
        digraph CareMate {

            graph [
                rankdir=TB,
                bgcolor="transparent",
                nodesep=0.35,
                ranksep=0.40
            ];

            node [
                shape=box,
                style="rounded,filled",
                fontname="Arial",
                fontsize=11,
                color="#CBD5E1",
                fillcolor="#FFFFFF",
                fontcolor="#1E293B",
                margin="0.22,0.12"
            ];

            edge [
                color="#94A3B8",
                arrowsize=0.7
            ];

            user [
                label="User Input",
                fillcolor="#E0F2EF",
                color="#0F766E"
            ];

            input_safety [
                label="Input Medical Guardrails"
            ];

            context [
                label="Conversation Context"
            ];

            retrieval [
                label="Semantic Retrieval"
            ];

            vector [
                label="FAISS Vector Store",
                fillcolor="#F0FDFA"
            ];

            knowledge [
                label="Health Knowledge Base",
                fillcolor="#F0FDFA"
            ];

            augmentation [
                label="Context Augmentation"
            ];

            gemini [
                label="Gemini Language Model",
                fillcolor="#E0F2EF",
                color="#0F766E"
            ];

            output_safety [
                label="Output Medical Guardrails"
            ];

            safe_response [
                label="Safety Response"
            ];

            response [
                label="Final Response",
                fillcolor="#E0F2EF",
                color="#0F766E"
            ];

            user -> input_safety;

            input_safety -> context [
                label=" Allowed"
            ];

            input_safety -> safe_response [
                label=" Blocked"
            ];

            context -> retrieval;

            knowledge -> vector [
                label=" Indexing",
                style=dashed
            ];

            vector -> retrieval [
                label=" Relevant chunks"
            ];

            retrieval -> augmentation;
            augmentation -> gemini;
            gemini -> output_safety;

            output_safety -> response [
                label=" Allowed"
            ];

            output_safety -> safe_response [
                label=" Blocked"
            ];

            safe_response -> response;
        }
        """
    )

    st.caption(
        "Diagram konseptual alur pemrosesan CareMate."
    )

    with st.expander(
        "Penjelasan setiap tahapan",
        expanded=False,
    ):

        for step in ARCHITECTURE_STEPS:

            st.markdown(
                f"**{step['number']}. "
                f"{step['title']}**"
            )

            st.write(step["description"])

            st.divider()


# ============================================================
# KNOWLEDGE BASE
# ============================================================

def render_knowledge_information() -> None:
    """Merender informasi basis pengetahuan."""

    st.subheader("Knowledge Base")

    st.write(
        "Knowledge base merupakan kumpulan dokumen "
        "yang digunakan sebagai sumber konteks "
        "dalam proses Retrieval-Augmented Generation."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Cakupan informasi**")

        st.markdown(
            """
            - Kesehatan umum
            - Penyakit umum
            - Diabetes
            - Hipertensi
            - Pola makan sehat
            - Kesehatan mental
            - Aktivitas fisik
            - Kesehatan tidur
            - Keamanan medis
            """
        )

    with col2:

        st.markdown("**Pemrosesan dokumen**")

        st.markdown(
            """
            1. Document loading
            2. Text splitting
            3. Embedding generation
            4. FAISS indexing
            5. Semantic retrieval
            """
        )

        st.markdown(
            "**Format dokumen:** PDF, Markdown, TXT"
        )

    st.info(
        "Kualitas jawaban dipengaruhi oleh kualitas, "
        "relevansi, dan kelengkapan dokumen yang "
        "tersedia pada knowledge base."
    )


# ============================================================
# MEDICAL SAFETY
# ============================================================

def render_medical_safety() -> None:
    """Merender informasi keamanan medis."""

    st.subheader("Medical Safety")

    st.write(
        "CareMate menerapkan medical guardrails sebagai "
        "lapisan pengamanan dalam pemrosesan pertanyaan "
        "dan jawaban terkait kesehatan."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Kemampuan aplikasi**")

        st.markdown(
            """
            - Menyediakan informasi kesehatan umum.
            - Memberikan penjelasan edukatif.
            - Menampilkan referensi jika tersedia.
            - Mendorong konsultasi dengan tenaga medis
              apabila diperlukan.
            """
        )

    with col2:

        st.markdown("**Batasan aplikasi**")

        st.markdown(
            """
            - Bukan alat diagnosis medis.
            - Bukan layanan pemberian resep.
            - Bukan pengganti pemeriksaan dokter.
            - Bukan layanan penanganan darurat.
            """
        )

    disclaimer = getattr(
        config,
        "MEDICAL_DISCLAIMER",
        DEFAULT_DISCLAIMER,
    )

    st.warning(str(disclaimer))

    st.caption(
        "Medical guardrails membantu mengurangi risiko, "
        "tetapi tidak menjamin seluruh jawaban AI "
        "selalu akurat atau aman."
    )


# ============================================================
# PRIVACY AND MEMORY
# ============================================================

def render_privacy_information() -> None:
    """Merender informasi privasi dan memory."""

    st.subheader("Privasi dan Conversation Memory")

    st.write(
        "CareMate menyediakan pengaturan conversation "
        "memory untuk memberikan kontrol kepada pengguna "
        "terhadap penggunaan konteks percakapan."
    )

    with st.expander(
        "Bagaimana conversation memory bekerja?",
        expanded=False,
    ):

        st.write(
            "Conversation memory membantu sistem "
            "memanfaatkan konteks percakapan sebelumnya "
            "untuk menghasilkan respons yang lebih "
            "berkesinambungan."
        )

        st.write(
            "Pengguna dapat mengatur penggunaan memory "
            "melalui sidebar aplikasi."
        )

    with st.expander(
        "Pengelolaan riwayat percakapan",
        expanded=False,
    ):

        st.markdown(
            """
            - Riwayat percakapan dikelola oleh Chat Service.
            - Pengguna dapat memulai percakapan baru.
            - Pengguna dapat menggunakan fitur penghapusan
              riwayat yang tersedia.
            - Penggunaan memory dan riwayat percakapan
              merupakan dua mekanisme yang berbeda.
            """
        )

    with st.expander(
        "Pemrosesan oleh layanan AI",
        expanded=False,
    ):

        st.write(
            "CareMate menggunakan layanan Gemini untuk "
            "pemrosesan AI. Pertanyaan dan konteks yang "
            "diperlukan dapat dikirimkan ke layanan tersebut."
        )

        st.write(
            "Menonaktifkan memory tidak berarti seluruh "
            "pemrosesan data oleh layanan AI eksternal "
            "ikut dinonaktifkan."
        )

    st.info(
        "Hindari memasukkan informasi sensitif seperti "
        "NIK, kata sandi, identitas pasien, atau dokumen "
        "rekam medis pribadi."
    )


# ============================================================
# TECHNOLOGY STACK
# ============================================================

def render_technology_stack() -> None:
    """Merender daftar teknologi aplikasi."""

    st.subheader("Technology Stack")

    st.caption(
        "Teknologi yang digunakan dalam pengembangan CareMate."
    )

    for start in range(0, len(TECHNOLOGY_STACK), 2):

        columns = st.columns(2)

        for column, technology in zip(
            columns,
            TECHNOLOGY_STACK[start:start + 2],
        ):

            with column:

                name = safe_text(
                    technology["name"]
                )

                category = safe_text(
                    technology["category"]
                )

                description = safe_text(
                    technology["description"]
                )

                package = technology["package"]

                version_html = ""

                if package:

                    installed_version = safe_text(
                        get_package_version(package)
                    )

                    version_html = (
                        f'<p style="font-size:12px;'
                        f'color:#64748B;margin-bottom:0;">'
                        f'Version: {installed_version}</p>'
                    )

                st.markdown(
                    f"""
                    <div class="cm-card"
                         style="min-height:150px;
                                margin-bottom:12px;">
                        <p style="font-size:12px;
                                  color:#64748B;
                                  margin-bottom:5px;">
                            {category}
                        </p>
                        <h4 style="color:#0F766E;
                                   margin-top:0;">
                            {name}
                        </h4>
                        <p style="font-size:14px;">
                            {description}
                        </p>
                        {version_html}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# ============================================================
# SYSTEM INFORMATION
# ============================================================

def render_system_information() -> None:
    """Merender informasi teknis yang aman ditampilkan."""

    st.subheader("Informasi Sistem")

    public_config = get_public_config()

    theme_info = get_theme_info()

    with st.expander(
        "Konfigurasi aplikasi",
        expanded=False,
    ):

        rows = [
            {
                "Parameter": "Application",
                "Value": APP_NAME,
            },
            {
                "Parameter": "Interface Framework",
                "Value": "Streamlit",
            },
            {
                "Parameter": "Architecture",
                "Value": "Retrieval-Augmented Generation",
            },
            {
                "Parameter": "Vector Engine",
                "Value": "FAISS",
            },
            {
                "Parameter": "Similarity Metric",
                "Value": "Cosine Similarity",
            },
            {
                "Parameter": "Embedding Model",
                "Value": str(
                    public_config["embedding_model"]
                ),
            },
            {
                "Parameter": "Chunk Size",
                "Value": str(
                    public_config["chunk_size"]
                ),
            },
            {
                "Parameter": "Chunk Overlap",
                "Value": str(
                    public_config["chunk_overlap"]
                ),
            },
            {
                "Parameter": "Retrieval Top K",
                "Value": str(
                    public_config["top_k"]
                ),
            },
            {
                "Parameter": "Temperature",
                "Value": str(
                    public_config["temperature"]
                ),
            },
            {
                "Parameter": "Maximum Output Tokens",
                "Value": str(
                    public_config["max_output_tokens"]
                ),
            },
            {
                "Parameter": "UI Theme",
                "Value": str(
                    theme_info.get(
                        "theme_name",
                        "CareMate Light",
                    )
                ),
            },
        ]

        st.table(rows)

    st.caption(
        "Informasi sistem hanya menampilkan konfigurasi "
        "publik dan tidak menampilkan API key, token, "
        "atau kredensial rahasia."
    )


# ============================================================
# APPLICATION LIMITATIONS
# ============================================================

def render_application_limitations() -> None:
    """Merender keterbatasan aplikasi."""

    st.subheader("Keterbatasan Sistem")

    st.markdown(
        """
        CareMate merupakan aplikasi berbasis AI yang
        memiliki beberapa keterbatasan:

        - Jawaban AI dapat mengandung kesalahan.
        - Informasi bergantung pada knowledge base
          dan konteks yang tersedia.
        - Sistem memerlukan koneksi internet untuk
          menggunakan layanan Gemini.
        - Ketersediaan layanan dipengaruhi oleh
          kuota dan kondisi API.
        - Informasi kesehatan dapat berubah seiring
          perkembangan ilmu kedokteran.
        - Dokumen PDF hasil pemindaian tanpa lapisan
          teks mungkin tidak dapat diproses.
        """
    )


# ============================================================
# PAGE FOOTER
# ============================================================

def render_about_footer() -> None:
    """Merender footer halaman."""

    st.divider()

    st.markdown(
        """
        <div class="cm-footer"
             style="text-align:center;padding:20px 0;">
            <strong style="color:#0F766E;">
                CareMate
            </strong>
            <p style="font-size:13px;color:#64748B;">
                AI-Powered Health Information Assistant
            </p>
            <p style="font-size:12px;color:#64748B;">
                Developed for educational and research purposes.
            </p>
            <p style="font-size:12px;color:#64748B;">
                &copy; 2026 CareMate.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# MAIN PAGE RENDERER
# ============================================================

def render_about_page() -> None:
    """Merender seluruh halaman Tentang CareMate."""

    render_page_header()

    render_application_overview()

    st.divider()

    render_objectives()

    st.divider()

    render_core_features()

    st.divider()

    render_system_architecture()

    st.divider()

    render_knowledge_information()

    st.divider()

    render_medical_safety()

    st.divider()

    render_privacy_information()

    st.divider()

    render_technology_stack()

    st.divider()

    render_system_information()

    st.divider()

    render_application_limitations()

    render_about_footer()


# ============================================================
# COMPONENT INFORMATION
# ============================================================

def get_about_page_info() -> Dict[str, Any]:
    """Mengambil informasi komponen About Page."""

    return {
        "component": COMPONENT_NAME,
        "version": COMPONENT_VERSION,
        "application": APP_NAME,
        "framework": "Streamlit",
        "language": "Indonesian",
        "application_overview": True,
        "application_objectives": True,
        "core_features": len(CORE_FEATURES),
        "system_architecture": True,
        "architecture_diagram": True,
        "architecture_steps": len(ARCHITECTURE_STEPS),
        "knowledge_base_information": True,
        "medical_safety": True,
        "medical_disclaimer": True,
        "privacy_information": True,
        "memory_information": True,
        "technology_stack": len(TECHNOLOGY_STACK),
        "system_information": True,
        "public_config_only": True,
        "application_limitations": True,
        "footer": True,
    }
