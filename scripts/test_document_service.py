
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch
from hashlib import sha256
import json


ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))


from services.document_service import get_document_service
from core.vector_store import get_vector_store


def main():

    print("=" * 65)
    print("CARE MATE - DOCUMENT SERVICE TEST")
    print("=" * 65)

    start_time = perf_counter()
    results = []

    def passed(name):
        results.append(name)
        print(f"{len(results):02d}. {name}: BERHASIL")

    try:

        with TemporaryDirectory(
            prefix="caremate_document_test_"
        ) as temp:

            root = Path(temp)

            knowledge_dir = root / "knowledge_base"
            documents_dir = root / "documents"
            vector_dir = root / "vector_store"

            knowledge_dir.mkdir()
            documents_dir.mkdir()
            vector_dir.mkdir()

            builtin_content = (
                "# Health Education\n\n"
                "Regular physical activity supports "
                "general health and wellbeing.\n\n"
                "Health information is educational "
                "and does not replace medical advice."
            ).encode("utf-8")

            additional_content = (
                "# Healthy Sleep\n\n"
                "Consistent sleeping schedules "
                "support general wellbeing."
            ).encode("utf-8")

            builtin_path = (
                knowledge_dir / "general_health.md"
            )

            builtin_path.write_bytes(builtin_content)

            with patch.multiple(
                "services.document_service",
                KNOWLEDGE_BASE_DIR=knowledge_dir,
                DOCUMENTS_DIR=documents_dir,
                VECTOR_STORE_DIR=vector_dir,
            ), patch(
                "core.vector_store.VECTOR_STORE_DIR",
                vector_dir,
            ):

                # ==========================================
                # 01. SERVICE INITIALIZATION
                # ==========================================

                service = get_document_service()

                assert service is not None
                assert service.knowledge_base_dir == knowledge_dir
                assert service.documents_dir == documents_dir
                assert service.vector_store_dir == vector_dir

                passed("Service initialization")

                # ==========================================
                # 02. SERVICE CONFIGURATION
                # ==========================================

                info = service.get_info()

                assert info["approval_required"] is True
                assert info["duplicate_detection"] is True
                assert info["builtin_deletion_allowed"] is False
                assert info["rebuild_confirmation_required"] is True
                assert info["max_file_size_bytes"] == 10 * 1024 * 1024

                passed("Service configuration")

                # ==========================================
                # 03. DOCUMENT LISTING
                # ==========================================

                documents = service.list_documents()

                assert len(documents) == 1
                assert documents[0].filename == "general_health.md"
                assert documents[0].is_builtin is True

                passed("Document listing")

                # ==========================================
                # 04. CATEGORY FILTERING
                # ==========================================

                builtin = service.list_documents(
                    category="knowledge_base"
                )

                additional = service.list_documents(
                    category="additional_document"
                )

                assert len(builtin) == 1
                assert len(additional) == 0

                passed("Category filtering")

                # ==========================================
                # 05. INVALID CATEGORY
                # ==========================================

                try:
                    service.list_documents(
                        category="invalid_category"
                    )
                except ValueError:
                    pass
                else:
                    raise AssertionError(
                        "Invalid category was accepted."
                    )

                passed("Invalid category rejection")

                # ==========================================
                # 06. DOCUMENT METADATA
                # ==========================================

                metadata = service.get_document_info(
                    "general_health.md"
                )

                assert metadata.filename == "general_health.md"
                assert metadata.file_type == ".md"
                assert metadata.is_builtin is True
                assert metadata.size_bytes == len(builtin_content)

                assert metadata.checksum == sha256(
                    builtin_content
                ).hexdigest()

                json.dumps(metadata.to_dict())

                passed("Document metadata")

                # ==========================================
                # 07. DOCUMENT PREVIEW
                # ==========================================

                preview = service.preview_document(
                    "general_health.md"
                )

                assert preview["title"] == "Health Education"
                assert preview["content"]
                assert preview["is_builtin"] is True
                assert preview["total_loaded_pages"] == 1

                passed("Document preview")

                # ==========================================
                # 08. PREVIEW TRUNCATION
                # ==========================================

                preview = service.preview_document(
                    "general_health.md",
                    max_chars=30,
                )

                assert len(preview["content"]) == 30
                assert preview["is_truncated"] is True

                passed("Preview truncation")

                # ==========================================
                # 09. VALID MARKDOWN
                # ==========================================

                result = service.validate_document(
                    "sleep_health.md",
                    additional_content,
                )

                assert result.success is True
                assert result.data["file_type"] == ".md"
                assert result.data["total_characters"] > 0

                json.dumps(result.to_dict())

                passed("Valid Markdown document")

                # ==========================================
                # 10. VALID TXT
                # ==========================================

                result = service.validate_document(
                    "nutrition.txt",
                    b"Balanced nutrition supports health.",
                )

                assert result.success is True
                assert result.data["file_type"] == ".txt"

                passed("Valid TXT document")

                # ==========================================
                # 11. UNSUPPORTED EXTENSION
                # ==========================================

                result = service.validate_document(
                    "invalid.exe",
                    b"Invalid document",
                )

                assert result.success is False

                passed("Unsupported file extension")

                # ==========================================
                # 12. EMPTY DOCUMENT
                # ==========================================

                result = service.validate_document(
                    "empty.txt",
                    b"",
                )

                assert result.success is False

                whitespace = service.validate_document(
                    "whitespace.txt",
                    b"   \n   ",
                )

                assert whitespace.success is False

                passed("Empty document rejection")

                # ==========================================
                # 13. MAXIMUM FILE SIZE
                # ==========================================

                limited_service = get_document_service(
                    max_file_size=32
                )

                result = limited_service.validate_document(
                    "large.txt",
                    b"A" * 33,
                )

                assert result.success is False

                passed("Maximum file size")

                # ==========================================
                # 14. PATH TRAVERSAL
                # ==========================================

                invalid_paths = [
                    "../outside.txt",
                    "..\\outside.txt",
                    "folder/file.txt",
                    "C:\\outside.txt",
                    "/outside.txt",
                ]

                for filename in invalid_paths:

                    result = service.validate_document(
                        filename,
                        b"Security test",
                    )

                    assert result.success is False

                passed("Path traversal protection")

                # ==========================================
                # 15. WINDOWS RESERVED NAMES
                # ==========================================

                for filename in [
                    "CON.txt",
                    "NUL.md",
                    "COM1.txt",
                    "LPT1.pdf",
                ]:

                    result = service.validate_document(
                        filename,
                        b"Security test",
                    )

                    assert result.success is False

                passed("Windows reserved filename")

                # ==========================================
                # 16. INVALID PDF
                # ==========================================

                result = service.validate_document(
                    "invalid.pdf",
                    b"This is not a PDF document.",
                )

                assert result.success is False

                passed("Invalid PDF rejection")

                # ==========================================
                # 17. IMPORT WITHOUT APPROVAL
                # ==========================================

                result = service.import_document(
                    "sleep_health.md",
                    additional_content,
                )

                assert result.success is False

                assert not (
                    documents_dir / "sleep_health.md"
                ).exists()

                passed("Import without approval")

                # ==========================================
                # 18. APPROVED IMPORT
                # ==========================================

                result = service.import_document(
                    "sleep_health.md",
                    additional_content,
                    approved=True,
                )

                assert result.success is True
                assert result.data["approved"] is True
                assert result.data["rebuild_required"] is True

                imported_path = (
                    documents_dir / "sleep_health.md"
                )

                assert imported_path.is_file()
                assert imported_path.read_bytes() == additional_content

                imported_info = service.get_document_info(
                    "sleep_health.md",
                    is_builtin=False,
                )

                assert imported_info.is_builtin is False

                passed("Approved document import")

                # ==========================================
                # 19. DUPLICATE FILENAME
                # ==========================================

                result = service.import_document(
                    "sleep_health.md",
                    b"Different document content.",
                    approved=True,
                )

                assert result.success is False

                result = service.import_document(
                    "SLEEP_HEALTH.MD",
                    b"Another different content.",
                    approved=True,
                )

                assert result.success is False

                assert imported_path.read_bytes() == additional_content

                passed("Duplicate filename detection")

                # ==========================================
                # 20. DUPLICATE CONTENT
                # ==========================================

                duplicate = service.find_duplicate(
                    additional_content
                )

                assert duplicate == "sleep_health.md"

                result = service.import_document(
                    "duplicate_sleep.md",
                    additional_content,
                    approved=True,
                )

                assert result.success is False

                assert not (
                    documents_dir / "duplicate_sleep.md"
                ).exists()

                passed("Duplicate content detection")

                # ==========================================
                # 21. BUILT-IN DOCUMENT PROTECTION
                # ==========================================

                result = service.delete_document(
                    "general_health.md",
                    confirmed=True,
                )

                assert result.success is False
                assert builtin_path.exists()
                assert builtin_path.read_bytes() == builtin_content

                passed("Built-in document protection")

                # ==========================================
                # 22. DELETION WITHOUT CONFIRMATION
                # ==========================================

                result = service.delete_document(
                    "sleep_health.md"
                )

                assert result.success is False
                assert imported_path.exists()

                passed("Document deletion confirmation")

                # ==========================================
                # 23. CONFIRMED DELETION
                # ==========================================

                result = service.delete_document(
                    "sleep_health.md",
                    confirmed=True,
                )

                assert result.success is True
                assert result.data["rebuild_required"] is True
                assert not imported_path.exists()

                passed("Confirmed document deletion")

                # ==========================================
                # 24. DOCUMENT STATISTICS
                # ==========================================

                result = service.import_document(
                    "sleep_health.md",
                    additional_content,
                    approved=True,
                )

                assert result.success is True

                statistics = service.get_statistics()

                assert statistics["total_documents"] == 2
                assert statistics["knowledge_base_documents"] == 1
                assert statistics["additional_documents"] == 1
                assert statistics["file_types"][".md"] == 2

                assert statistics["total_size_bytes"] == (
                    len(builtin_content)
                    + len(additional_content)
                )

                passed("Document statistics")

                # ==========================================
                # 25. FAISS REBUILD INTEGRATION
                # ==========================================

                print("\n[FAISS REBUILD INTEGRATION]")
                print("Memproses temporary knowledge base...")

                result = service.rebuild_knowledge_base()

                assert result.success is False

                assert not (
                    vector_dir / "index.faiss"
                ).exists()

                result = service.rebuild_knowledge_base(
                    confirmed=True
                )

                assert result.success is True, result.message
                assert result.data["source_files"] == 2
                assert result.data["total_chunks"] > 0
                assert result.data["reload_required"] is True

                index_path = vector_dir / "index.faiss"
                metadata_path = vector_dir / "documents.json"

                assert index_path.is_file()
                assert metadata_path.is_file()

                vector_info = service.get_vector_store_info()

                assert vector_info["available"] is True

                assert vector_info["total_vectors"] == (
                    result.data["total_chunks"]
                )

                vector_store = get_vector_store()
                vector_store.storage_path = vector_dir
                vector_store.load()

                search_results = vector_store.search(
                    "Healthy sleep and sleeping schedules",
                    top_k=2,
                )

                assert search_results

                indexed_filenames = {
                    document.metadata.get("filename")
                    for document in vector_store.documents
                }

                assert "general_health.md" in indexed_filenames
                assert "sleep_health.md" in indexed_filenames

                # Verifikasi kegagalan rebuild tidak
                # mengganti indeks yang sudah tersedia.

                original_index = index_path.read_bytes()
                original_metadata = metadata_path.read_bytes()

                broken_path = documents_dir / "broken.txt"
                broken_path.write_bytes(b"")

                failed_rebuild = service.rebuild_knowledge_base(
                    confirmed=True
                )

                assert failed_rebuild.success is False
                assert index_path.read_bytes() == original_index
                assert metadata_path.read_bytes() == original_metadata

                broken_path.unlink()

                passed("FAISS rebuild integration")

        # ==============================================
        # FINAL VALIDATION
        # ==============================================

        assert len(results) == 25

        elapsed = perf_counter() - start_time

        print("\n" + "=" * 65)
        print("FINAL VALIDATION")
        print("=" * 65)

        for number, name in enumerate(results, start=1):
            print(f"{number:02d}. {name}: BERHASIL")

        print(f"\nSuccessful tests: {len(results)}/25")
        print(f"Total processing time: {elapsed:.4f} detik")

        print("\n" + "=" * 65)
        print("DOCUMENT SERVICE TEST BERHASIL")
        print("=" * 65)

    except Exception as error:

        print("\n" + "=" * 65)
        print("DOCUMENT SERVICE TEST GAGAL")
        print("=" * 65)

        print(f"Successful tests: {len(results)}/25")
        print(f"Jenis error: {type(error).__name__}")
        print(f"Detail: {error}")

        raise SystemExit(1)


if __name__ == "__main__":
    main()
