
import sys
from pathlib import Path
from time import perf_counter


ROOT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT_DIR))


from config import CHUNK_SIZE, CHUNK_OVERLAP

from core.document_loader import load_knowledge_base

from core.text_splitter import (
    split_documents,
    get_chunk_statistics,
)


def main():

    print("=" * 60)
    print("CareMate - Document Processing Test")
    print("=" * 60)

    start_time = perf_counter()

    try:

        print("\n[1] LOADING KNOWLEDGE BASE\n")

        documents = load_knowledge_base()

        if not documents:
            raise ValueError(
                "Knowledge base kosong."
            )

        for index, document in enumerate(
            documents, start=1
        ):
            print(
                f"{index}. "
                f"{document.metadata['filename']} "
                f"({len(document.page_content)} karakter)"
            )

        print(f"\nTotal documents: {len(documents)}")

        print("\n[2] TEXT SPLITTING\n")

        print(f"Chunk size: {CHUNK_SIZE}")
        print(f"Chunk overlap: {CHUNK_OVERLAP}")

        chunks = split_documents(documents)

        if not chunks:
            raise ValueError(
                "Tidak ada chunk yang dihasilkan."
            )

        statistics = get_chunk_statistics(chunks)

        print("\n[3] CHUNK STATISTICS\n")

        for key, value in statistics.items():
            print(f"{key}: {value}")

        print("\n[4] SAMPLE CHUNK\n")

        sample = chunks[0]

        print("Content:")
        print("-" * 60)
        print(sample.page_content)
        print("-" * 60)

        print("\nMetadata:")

        for key, value in sample.metadata.items():
            print(f"{key}: {value}")

        print("\n[5] VALIDATION\n")

        assert len(documents) == 9, (
            "Jumlah dokumen tidak sesuai."
        )

        assert len(chunks) > 0

        assert all(
            chunk.page_content.strip()
            for chunk in chunks
        )

        assert all(
            len(chunk.page_content) <= CHUNK_SIZE
            for chunk in chunks
        )

        assert all(
            "chunk_id" in chunk.metadata
            for chunk in chunks
        )

        assert all(
            "source" in chunk.metadata
            for chunk in chunks
        )

        assert len({
            chunk.metadata["chunk_id"]
            for chunk in chunks
        }) == len(chunks)

        elapsed = perf_counter() - start_time

        print("Document validation: BERHASIL")
        print("Chunk validation: BERHASIL")
        print("Metadata validation: BERHASIL")

        print(f"Processing time: {elapsed:.4f} detik")

        print("\n" + "=" * 60)
        print("DOCUMENT PROCESSING TEST BERHASIL")
        print("=" * 60)

    except Exception as error:

        print("\nDOCUMENT PROCESSING TEST GAGAL")
        print(f"Jenis error: {type(error).__name__}")
        print(f"Detail: {error}")

        raise SystemExit(1)


if __name__ == "__main__":
    main()
