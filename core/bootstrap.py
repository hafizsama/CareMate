
import logging
from threading import Lock

import streamlit as st

from core.document_loader import load_knowledge_base
from core.text_splitter import split_documents
from core.vector_store import (
    VECTOR_STORE_DIR,
    get_vector_store,
)


logger = logging.getLogger(__name__)


@st.cache_resource
def get_initialization_lock():
    """Menyediakan lock bersama untuk seluruh sesi."""
    return Lock()


def ensure_knowledge_base() -> bool:
    """Memastikan FAISS index tersedia sebelum aplikasi berjalan."""

    index_path = VECTOR_STORE_DIR / "index.faiss"
    documents_path = VECTOR_STORE_DIR / "documents.json"

    with get_initialization_lock():

        if index_path.is_file() and documents_path.is_file():
            return False

        logger.info(
            "Knowledge base index not found. "
            "Starting automatic initialization."
        )

        documents = load_knowledge_base()

        if not documents:
            raise ValueError("Knowledge base kosong.")

        chunks = split_documents(documents)

        if not chunks:
            raise ValueError("Tidak ada chunk yang dihasilkan.")

        VECTOR_STORE_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        vector_store = get_vector_store()

        info = vector_store.build(chunks)

        if info["total_vectors"] != len(chunks):
            raise RuntimeError(
                "Jumlah vector tidak sesuai dengan chunks."
            )

        vector_store.save()

        verified_info = get_vector_store().load()

        if verified_info["total_vectors"] != len(chunks):
            raise RuntimeError(
                "Validasi FAISS index gagal."
            )

        logger.info(
            "Knowledge base initialization completed. "
            "Total vectors: %s",
            info["total_vectors"],
        )

        return True
