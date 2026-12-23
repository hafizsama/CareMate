
import sys
from pathlib import Path
from time import perf_counter


ROOT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT_DIR))


from core.document_loader import load_knowledge_base
from core.text_splitter import split_documents
from core.vector_store import get_vector_store


def main():

    print("=" * 60)
    print("CareMate - Knowledge Base Builder")
    print("=" * 60)

    start_time = perf_counter()

    try:

        print("\n[1] LOADING KNOWLEDGE BASE\n")

        documents = load_knowledge_base()

        if not documents:
            raise ValueError(
                "Knowledge base kosong."
            )

        print(f"Total documents: {len(documents)}")
        print("Document loading: BERHASIL")

        print("\n[2] SPLITTING DOCUMENTS\n")

        chunks = split_documents(documents)

        if not chunks:
            raise ValueError(
                "Tidak ada chunk yang dihasilkan."
            )

        print(f"Total chunks: {len(chunks)}")
        print("Text splitting: BERHASIL")

        print("\n[3] GENERATING EMBEDDINGS\n")

        print(
            "Memproses seluruh chunks "
            "menggunakan Gemini Embedding..."
        )

        vector_store = get_vector_store()

        info = vector_store.build(chunks)

        print("Embedding generation: BERHASIL")

        print("\n[4] BUILDING FAISS INDEX\n")

        for key, value in info.items():
            print(f"{key}: {value}")

        print("FAISS indexing: BERHASIL")

        print("\n[5] SAVING VECTOR STORE\n")

        storage_path = vector_store.save()

        print(f"Storage path: {storage_path}")

        for file in storage_path.iterdir():

            if file.is_file():

                size = file.stat().st_size / 1024

                print(
                    f"- {file.name}: "
                    f"{size:.2f} KB"
                )

        print("Vector store saving: BERHASIL")

        print("\n[6] FINAL VALIDATION\n")

        assert info["total_vectors"] == len(chunks)

        assert info["total_documents"] == len(chunks)

        assert (
            storage_path / "index.faiss"
        ).exists()

        assert (
            storage_path / "documents.json"
        ).exists()

        elapsed = perf_counter() - start_time

        print(f"Source documents: {len(documents)}")
        print(f"Total chunks: {len(chunks)}")
        print(f"Indexed vectors: {info['total_vectors']}")
        print(f"Vector dimension: {info['dimension']}")
        print(f"Processing time: {elapsed:.2f} detik")

        print("\n" + "=" * 60)
        print("KNOWLEDGE BASE BUILD BERHASIL")
        print("=" * 60)

    except Exception as error:

        print("\nKNOWLEDGE BASE BUILD GAGAL")
        print(f"Jenis error: {type(error).__name__}")
        print(f"Detail: {error}")

        raise SystemExit(1)


if __name__ == "__main__":
    main()
