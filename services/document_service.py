
from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import RLock
from time import perf_counter
from typing import Any, Dict, List, Optional
import shutil

from core.document_loader import (
    SUPPORTED_EXTENSIONS,
    KNOWLEDGE_BASE_DIR,
    DOCUMENTS_DIR,
    load_document,
)

from core.text_splitter import (
    split_documents,
    get_chunk_statistics,
)

from core.vector_store import (
    VECTOR_STORE_DIR,
    get_vector_store,
)


# ==========================================================
# CONFIGURATION
# ==========================================================

MAX_FILE_SIZE = 10 * 1024 * 1024

MAX_PREVIEW_CHARS = 5000

DOCUMENT_LOCK = RLock()


# ==========================================================
# DOCUMENT INFORMATION
# ==========================================================

@dataclass
class DocumentInfo:
    """Informasi dokumen CareMate."""

    filename: str

    title: str

    file_type: str

    category: str

    size_bytes: int

    modified_at: str

    checksum: str

    path: str

    is_builtin: bool = False

    @property
    def size_kb(self) -> float:
        return round(
            self.size_bytes / 1024,
            2,
        )

    def to_dict(self) -> Dict[str, Any]:

        return {
            "filename": self.filename,
            "title": self.title,
            "file_type": self.file_type,
            "category": self.category,
            "size_bytes": self.size_bytes,
            "size_kb": self.size_kb,
            "modified_at": self.modified_at,
            "checksum": self.checksum,
            "path": self.path,
            "is_builtin": self.is_builtin,
        }


# ==========================================================
# DOCUMENT OPERATION RESULT
# ==========================================================

@dataclass
class DocumentResult:
    """Hasil operasi Document Service."""

    success: bool

    message: str

    filename: str = ""

    data: Dict[str, Any] = field(
        default_factory=dict
    )

    processing_time: float = 0.0

    def to_dict(self) -> Dict[str, Any]:

        return {
            "success": self.success,
            "message": self.message,
            "filename": self.filename,
            "data": self.data,
            "processing_time": self.processing_time,
        }


# ==========================================================
# DOCUMENT SERVICE
# ==========================================================

class DocumentService:
    """Pengelolaan knowledge base CareMate."""

    def __init__(
        self,
        max_file_size: int = MAX_FILE_SIZE,
    ):

        if max_file_size < 1:
            raise ValueError(
                "Batas ukuran file harus positif."
            )

        self.max_file_size = max_file_size

        self.knowledge_base_dir = (
            KNOWLEDGE_BASE_DIR
        )

        self.documents_dir = DOCUMENTS_DIR

        self.vector_store_dir = VECTOR_STORE_DIR

        self.knowledge_base_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.documents_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    # ======================================================
    # FILE SECURITY
    # ======================================================

    def _validate_filename(
        self,
        filename: str,
    ) -> str:

        if not isinstance(filename, str):
            raise TypeError(
                "Nama file harus berupa string."
            )

        filename = filename.strip()

        if not filename:
            raise ValueError(
                "Nama file tidak boleh kosong."
            )

        if filename in {".", ".."}:
            raise ValueError(
                "Nama file tidak valid."
            )

        invalid_characters = (
            '/', '\\', ':', '*', '?',
            '"', '<', '>', '|',
        )

        if any(
            char in filename
            for char in invalid_characters
        ):
            raise ValueError(
                "Nama file mengandung karakter terlarang."
            )

        if any(
            ord(char) < 32
            for char in filename
        ):
            raise ValueError(
                "Nama file mengandung karakter kontrol."
            )

        if filename.endswith((".", " ")):
            raise ValueError(
                "Akhiran nama file tidak valid."
            )

        reserved_names = {
            "CON", "PRN", "AUX", "NUL",
            *{
                f"COM{i}"
                for i in range(1, 10)
            },
            *{
                f"LPT{i}"
                for i in range(1, 10)
            },
        }

        if filename.split(".")[0].upper() in reserved_names:
            raise ValueError(
                "Nama file merupakan nama khusus Windows."
            )

        extension = Path(
            filename
        ).suffix.lower()

        if extension not in SUPPORTED_EXTENSIONS:
            raise ValueError(
                "Format dokumen tidak didukung. "
                "Gunakan MD, TXT, atau PDF."
            )

        return filename

    def _safe_path(
        self,
        directory: Path,
        filename: str,
    ) -> Path:

        filename = self._validate_filename(
            filename
        )

        directory = directory.resolve()

        candidate = directory / filename

        if candidate.is_symlink():
            raise ValueError(
                "Symbolic link tidak diizinkan."
            )

        path = candidate.resolve()

        if path.parent != directory:
            raise ValueError(
                "Akses di luar direktori tidak diizinkan."
            )

        return path

    def _calculate_checksum(
        self,
        content: bytes,
    ) -> str:

        return sha256(content).hexdigest()

    def _file_checksum(
        self,
        file_path: Path,
    ) -> str:

        digest = sha256()

        with file_path.open("rb") as file:

            for block in iter(
                lambda: file.read(65536),
                b"",
            ):
                digest.update(block)

        return digest.hexdigest()

    # ======================================================
    # DOCUMENT DISCOVERY
    # ======================================================

    def _get_document_paths(
        self,
        directory: Path,
    ) -> List[Path]:

        paths = []

        for path in sorted(
            directory.iterdir()
        ):

            if path.is_symlink():
                continue

            if not path.is_file():
                continue

            if (
                path.suffix.lower()
                not in SUPPORTED_EXTENSIONS
            ):
                continue

            paths.append(
                self._safe_path(
                    directory,
                    path.name,
                )
            )

        return paths

    def _get_all_paths(
        self,
    ) -> List[Path]:

        return (
            self._get_document_paths(
                self.knowledge_base_dir
            )
            +
            self._get_document_paths(
                self.documents_dir
            )
        )

    # ======================================================
    # DOCUMENT METADATA
    # ======================================================

    def _build_document_info(
        self,
        file_path: Path,
        is_builtin: bool,
    ) -> DocumentInfo:

        stat = file_path.stat()

        title = (
            file_path.stem
            .replace("_", " ")
            .replace("-", " ")
            .title()
        )

        modified_at = datetime.fromtimestamp(
            stat.st_mtime,
            tz=timezone.utc,
        ).isoformat()

        return DocumentInfo(
            filename=file_path.name,
            title=title,
            file_type=file_path.suffix.lower(),
            category=(
                "knowledge_base"
                if is_builtin
                else "additional_document"
            ),
            size_bytes=stat.st_size,
            modified_at=modified_at,
            checksum=self._file_checksum(
                file_path
            ),
            path=str(file_path),
            is_builtin=is_builtin,
        )

    def list_documents(
        self,
        category: Optional[str] = None,
    ) -> List[DocumentInfo]:
        """Menampilkan daftar dokumen."""

        valid_categories = {
            None,
            "knowledge_base",
            "additional_document",
        }

        if category not in valid_categories:
            raise ValueError(
                "Kategori dokumen tidak valid."
            )

        results = []

        with DOCUMENT_LOCK:

            if category in {
                None,
                "knowledge_base",
            }:

                for path in self._get_document_paths(
                    self.knowledge_base_dir
                ):

                    results.append(
                        self._build_document_info(
                            path,
                            is_builtin=True,
                        )
                    )

            if category in {
                None,
                "additional_document",
            }:

                for path in self._get_document_paths(
                    self.documents_dir
                ):

                    results.append(
                        self._build_document_info(
                            path,
                            is_builtin=False,
                        )
                    )

        return results

    def get_document_info(
        self,
        filename: str,
        *,
        is_builtin: bool = True,
    ) -> DocumentInfo:

        directory = (
            self.knowledge_base_dir
            if is_builtin
            else self.documents_dir
        )

        path = self._safe_path(
            directory,
            filename,
        )

        with DOCUMENT_LOCK:

            if not path.is_file():
                raise FileNotFoundError(
                    "Dokumen tidak ditemukan."
                )

            return self._build_document_info(
                path,
                is_builtin=is_builtin,
            )

    # ======================================================
    # DOCUMENT PREVIEW
    # ======================================================

    def preview_document(
        self,
        filename: str,
        *,
        is_builtin: bool = True,
        max_chars: int = MAX_PREVIEW_CHARS,
    ) -> Dict[str, Any]:

        if max_chars < 1:
            raise ValueError(
                "Batas preview harus positif."
            )

        directory = (
            self.knowledge_base_dir
            if is_builtin
            else self.documents_dir
        )

        path = self._safe_path(
            directory,
            filename,
        )

        with DOCUMENT_LOCK:

            documents = load_document(path)

            if not documents:
                raise ValueError(
                    "Dokumen tidak memiliki teks."
                )

            text = "\n\n".join(
                document.page_content
                for document in documents
            )

            return {
                "filename": path.name,
                "title": documents[0].metadata.get(
                    "title",
                    path.stem,
                ),
                "content": text[:max_chars],
                "total_characters": len(text),
                "total_loaded_pages": len(documents),
                "is_truncated": len(text) > max_chars,
                "is_builtin": is_builtin,
            }

    # ======================================================
    # DOCUMENT VALIDATION
    # ======================================================

    def validate_document(
        self,
        filename: str,
        content: bytes,
    ) -> DocumentResult:

        start_time = perf_counter()

        try:

            filename = self._validate_filename(
                filename
            )

            if not isinstance(content, bytes):
                raise TypeError(
                    "Isi dokumen harus berupa bytes."
                )

            if not content:
                raise ValueError(
                    "Dokumen tidak boleh kosong."
                )

            if len(content) > self.max_file_size:
                raise ValueError(
                    "Ukuran dokumen melebihi batas."
                )

            extension = Path(
                filename
            ).suffix.lower()

            if extension == ".pdf":

                if not content.startswith(b"%PDF-"):
                    raise ValueError(
                        "Header PDF tidak valid."
                    )

            else:

                text = content.decode(
                    "utf-8-sig"
                )

                if not text.strip():
                    raise ValueError(
                        "Dokumen tidak memiliki teks."
                    )

                if "\x00" in text:
                    raise ValueError(
                        "Dokumen mengandung data biner."
                    )

            with TemporaryDirectory() as temp:

                temp_path = (
                    Path(temp) / filename
                )

                temp_path.write_bytes(content)

                documents = load_document(
                    temp_path
                )

                if not documents:
                    raise ValueError(
                        "Tidak ada teks yang dapat dibaca."
                    )

                total_characters = sum(
                    len(document.page_content)
                    for document in documents
                )

            return DocumentResult(
                success=True,
                message="Validasi dokumen berhasil.",
                filename=filename,
                data={
                    "file_type": extension,
                    "size_bytes": len(content),
                    "checksum": (
                        self._calculate_checksum(
                            content
                        )
                    ),
                    "total_loaded_pages": len(
                        documents
                    ),
                    "total_characters": (
                        total_characters
                    ),
                },
                processing_time=round(
                    perf_counter() - start_time,
                    4,
                ),
            )

        except Exception as error:

            return DocumentResult(
                success=False,
                message=str(error),
                filename=str(filename),
                processing_time=round(
                    perf_counter() - start_time,
                    4,
                ),
            )

    # ======================================================
    # DUPLICATE DETECTION
    # ======================================================

    def find_duplicate(
        self,
        content: bytes,
    ) -> Optional[str]:

        checksum = self._calculate_checksum(
            content
        )

        with DOCUMENT_LOCK:

            for path in self._get_all_paths():

                if (
                    self._file_checksum(path)
                    == checksum
                ):
                    return path.name

        return None

    # ======================================================
    # DOCUMENT IMPORT
    # ======================================================

    def import_document(
        self,
        filename: str,
        content: bytes,
        *,
        approved: bool = False,
    ) -> DocumentResult:

        start_time = perf_counter()

        if approved is not True:

            return DocumentResult(
                success=False,
                message=(
                    "Dokumen memerlukan persetujuan "
                    "sebelum diimpor."
                ),
                filename=str(filename),
            )

        validation = self.validate_document(
            filename,
            content,
        )

        if not validation.success:
            return validation

        try:

            filename = validation.filename

            with DOCUMENT_LOCK:

                path = self._safe_path(
                    self.documents_dir,
                    filename,
                )

                existing_names = {
                    item.name.casefold()
                    for item in self._get_all_paths()
                }

                if (
                    path.exists()
                    or filename.casefold()
                    in existing_names
                ):
                    raise FileExistsError(
                        "Nama dokumen sudah digunakan."
                    )

                duplicate = self.find_duplicate(
                    content
                )

                if duplicate:
                    raise ValueError(
                        "Isi dokumen sudah tersedia: "
                        f"{duplicate}"
                    )

                created = False

                try:

                    with path.open("xb") as file:

                        created = True

                        file.write(content)

                except Exception:

                    if created:
                        path.unlink(
                            missing_ok=True
                        )

                    raise

            return DocumentResult(
                success=True,
                message=(
                    "Dokumen berhasil diimpor. "
                    "Rebuild diperlukan agar dokumen "
                    "masuk ke vector store."
                ),
                filename=filename,
                data={
                    **validation.data,
                    "rebuild_required": True,
                    "approved": True,
                },
                processing_time=round(
                    perf_counter() - start_time,
                    4,
                ),
            )

        except Exception as error:

            return DocumentResult(
                success=False,
                message=str(error),
                filename=filename,
                processing_time=round(
                    perf_counter() - start_time,
                    4,
                ),
            )

    # ======================================================
    # DOCUMENT REMOVAL
    # ======================================================

    def delete_document(
        self,
        filename: str,
        *,
        confirmed: bool = False,
    ) -> DocumentResult:

        if confirmed is not True:

            return DocumentResult(
                success=False,
                message=(
                    "Penghapusan memerlukan konfirmasi."
                ),
                filename=str(filename),
            )

        try:

            with DOCUMENT_LOCK:

                path = self._safe_path(
                    self.documents_dir,
                    filename,
                )

                if not path.is_file():
                    raise FileNotFoundError(
                        "Dokumen tambahan tidak ditemukan."
                    )

                path.unlink()

            return DocumentResult(
                success=True,
                message=(
                    "Dokumen tambahan berhasil dihapus. "
                    "Lakukan rebuild untuk memperbarui "
                    "vector store."
                ),
                filename=filename,
                data={
                    "rebuild_required": True,
                },
            )

        except Exception as error:

            return DocumentResult(
                success=False,
                message=str(error),
                filename=str(filename),
            )

    # ======================================================
    # KNOWLEDGE BASE STATISTICS
    # ======================================================

    def get_statistics(
        self,
    ) -> Dict[str, Any]:

        documents = self.list_documents()

        builtin_count = sum(
            document.is_builtin
            for document in documents
        )

        additional_count = (
            len(documents) - builtin_count
        )

        formats = {}

        for document in documents:

            extension = document.file_type

            formats[extension] = (
                formats.get(extension, 0) + 1
            )

        total_size = sum(
            document.size_bytes
            for document in documents
        )

        return {
            "total_documents": len(documents),
            "knowledge_base_documents": (
                builtin_count
            ),
            "additional_documents": (
                additional_count
            ),
            "total_size_bytes": total_size,
            "total_size_kb": round(
                total_size / 1024,
                2,
            ),
            "file_types": formats,
        }

    # ======================================================
    # VECTOR STORE INFORMATION
    # ======================================================

    def get_vector_store_info(
        self,
    ) -> Dict[str, Any]:

        try:

            with DOCUMENT_LOCK:

                vector_store = get_vector_store()

                info = vector_store.load()

                return {
                    "available": True,
                    **info,
                }

        except Exception as error:

            return {
                "available": False,
                "error": str(error),
                "storage_path": str(
                    self.vector_store_dir
                ),
            }

    # ======================================================
    # KNOWLEDGE BASE REBUILD
    # ======================================================

    def rebuild_knowledge_base(
        self,
        *,
        confirmed: bool = False,
    ) -> DocumentResult:

        start_time = perf_counter()

        if confirmed is not True:

            return DocumentResult(
                success=False,
                message=(
                    "Rebuild memerlukan konfirmasi."
                ),
            )

        try:

            with DOCUMENT_LOCK:

                paths = self._get_all_paths()

                documents = []

                for path in paths:

                    loaded = load_document(path)

                    if not loaded:
                        raise ValueError(
                            "Dokumen tidak memiliki teks: "
                            f"{path.name}"
                        )

                    documents.extend(loaded)

                if not documents:
                    raise ValueError(
                        "Knowledge base kosong."
                    )

                chunks = split_documents(
                    documents
                )

                if not chunks:
                    raise ValueError(
                        "Tidak ada chunk yang dihasilkan."
                    )

                chunk_statistics = (
                    get_chunk_statistics(chunks)
                )

                vector_store = get_vector_store()

                info = vector_store.build(
                    chunks
                )

                if (
                    info["total_vectors"]
                    != len(chunks)
                ):
                    raise RuntimeError(
                        "Jumlah vector tidak sesuai."
                    )

                if (
                    info["total_documents"]
                    != len(chunks)
                ):
                    raise RuntimeError(
                        "Jumlah metadata tidak sesuai."
                    )

                self.vector_store_dir.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                filenames = (
                    "index.faiss",
                    "documents.json",
                )

                with TemporaryDirectory(
                    prefix="caremate_rebuild_",
                    dir=self.vector_store_dir.parent,
                ) as temp:

                    temp_dir = Path(temp)

                    staged_dir = (
                        temp_dir / "staged"
                    )

                    backup_dir = (
                        temp_dir / "backup"
                    )

                    backup_dir.mkdir()

                    # Simpan indeks baru di direktori
                    # sementara terlebih dahulu.

                    vector_store.storage_path = (
                        staged_dir
                    )

                    vector_store.save()

                    # Validasi indeks baru sebelum
                    # mengganti indeks lama.

                    verified_info = (
                        vector_store.load()
                    )

                    if (
                        verified_info["total_vectors"]
                        != len(chunks)
                    ):
                        raise RuntimeError(
                            "Validasi indeks baru gagal."
                        )

                    # Backup indeks lama.

                    for name in filenames:

                        original = (
                            self.vector_store_dir
                            / name
                        )

                        if original.exists():

                            shutil.copy2(
                                original,
                                backup_dir / name,
                            )

                    # Publikasikan indeks baru.

                    try:

                        for name in filenames:

                            source = (
                                staged_dir / name
                            )

                            destination = (
                                self.vector_store_dir
                                / name
                            )

                            source.replace(
                                destination
                            )

                        vector_store.storage_path = (
                            self.vector_store_dir
                        )

                        final_info = (
                            vector_store.load()
                        )

                    except Exception:

                        # Pulihkan indeks lama jika
                        # proses publikasi gagal.

                        for name in filenames:

                            backup = (
                                backup_dir / name
                            )

                            destination = (
                                self.vector_store_dir
                                / name
                            )

                            if backup.exists():

                                shutil.copy2(
                                    backup,
                                    destination,
                                )

                            else:

                                destination.unlink(
                                    missing_ok=True
                                )

                        raise

            return DocumentResult(
                success=True,
                message=(
                    "Knowledge base berhasil dibangun "
                    "ulang. Muat ulang RAG Engine "
                    "untuk menggunakan indeks terbaru."
                ),
                data={
                    "source_files": len(paths),
                    "loaded_documents": len(
                        documents
                    ),
                    "total_chunks": len(chunks),
                    "chunk_statistics": (
                        chunk_statistics
                    ),
                    "vector_store": final_info,
                    "reload_required": True,
                },
                processing_time=round(
                    perf_counter() - start_time,
                    4,
                ),
            )

        except Exception as error:

            return DocumentResult(
                success=False,
                message=str(error),
                processing_time=round(
                    perf_counter() - start_time,
                    4,
                ),
            )

    # ======================================================
    # SERVICE INFORMATION
    # ======================================================

    def get_info(
        self,
    ) -> Dict[str, Any]:

        return {
            "service": "CareMate Document Service",
            "supported_extensions": sorted(
                SUPPORTED_EXTENSIONS
            ),
            "max_file_size_bytes": (
                self.max_file_size
            ),
            "max_file_size_mb": round(
                self.max_file_size / (1024 * 1024),
                2,
            ),
            "knowledge_base_directory": str(
                self.knowledge_base_dir
            ),
            "documents_directory": str(
                self.documents_dir
            ),
            "vector_store_directory": str(
                self.vector_store_dir
            ),
            "approval_required": True,
            "duplicate_detection": True,
            "builtin_deletion_allowed": False,
            "rebuild_confirmation_required": True,
        }


# ==========================================================
# FACTORY
# ==========================================================

def get_document_service(
    max_file_size: int = MAX_FILE_SIZE,
) -> DocumentService:
    """Factory untuk CareMate Document Service."""

    return DocumentService(
        max_file_size=max_file_size,
    )
