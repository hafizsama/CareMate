
from pathlib import Path
from typing import List

from langchain_core.documents import Document
from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".md", ".txt", ".pdf"}

BASE_DIR = Path(__file__).resolve().parent.parent

KNOWLEDGE_BASE_DIR = BASE_DIR / "data" / "knowledge_base"
DOCUMENTS_DIR = BASE_DIR / "data" / "documents"


def extract_title(text: str, fallback: str) -> str:
    """Mengambil judul dari heading Markdown."""

    for line in text.splitlines():
        line = line.strip()

        if line.startswith("# "):
            return line[2:].strip()

    return fallback.replace("_", " ").title()


def load_text_document(file_path: Path) -> List[Document]:
    """Membaca dokumen Markdown dan TXT."""

    text = file_path.read_text(
        encoding="utf-8-sig"
    ).strip()

    if not text:
        return []

    title = extract_title(text, file_path.stem)

    return [
        Document(
            page_content=text,
            metadata={
                "source": str(file_path),
                "filename": file_path.name,
                "title": title,
                "category": file_path.stem,
                "file_type": file_path.suffix.lower(),
                "page": 1,
            },
        )
    ]


def load_pdf_document(file_path: Path) -> List[Document]:
    """Membaca dokumen PDF berdasarkan halaman."""

    reader = PdfReader(str(file_path))
    documents = []

    for page_number, page in enumerate(
        reader.pages, start=1
    ):
        text = (page.extract_text() or "").strip()

        if not text:
            continue

        documents.append(
            Document(
                page_content=text,
                metadata={
                    "source": str(file_path),
                    "filename": file_path.name,
                    "title": file_path.stem.replace(
                        "_", " "
                    ).title(),
                    "category": file_path.stem,
                    "file_type": ".pdf",
                    "page": page_number,
                },
            )
        )

    return documents


def load_document(file_path: Path) -> List[Document]:
    """Memilih loader sesuai format dokumen."""

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Dokumen tidak ditemukan: {file_path}"
        )

    extension = file_path.suffix.lower()

    if extension in {".md", ".txt"}:
        return load_text_document(file_path)

    if extension == ".pdf":
        return load_pdf_document(file_path)

    return []


def load_directory(directory: Path) -> List[Document]:
    """Membaca seluruh dokumen dalam direktori."""

    directory = Path(directory)

    if not directory.exists():
        raise FileNotFoundError(
            f"Direktori tidak ditemukan: {directory}"
        )

    documents = []

    for file_path in sorted(directory.rglob("*")):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        try:
            loaded = load_document(file_path)
            documents.extend(loaded)

        except Exception as error:
            raise RuntimeError(
                f"Gagal membaca {file_path.name}"
            ) from error

    return documents


def load_knowledge_base() -> List[Document]:
    """Memuat seluruh knowledge base CareMate."""

    return load_directory(KNOWLEDGE_BASE_DIR)


def load_all_documents() -> List[Document]:
    """Memuat knowledge base dan dokumen tambahan."""

    documents = load_knowledge_base()

    if DOCUMENTS_DIR.exists():
        documents.extend(
            load_directory(DOCUMENTS_DIR)
        )

    return documents
