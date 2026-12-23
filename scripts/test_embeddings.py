
import sys
from pathlib import Path
from time import perf_counter

import numpy as np


ROOT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT_DIR))


from core.embeddings import get_embeddings
from core.document_loader import load_knowledge_base
from core.text_splitter import split_documents


def cosine_similarity(vector_a, vector_b):
    """Menghitung kemiripan antara dua vector."""

    a = np.asarray(vector_a, dtype=np.float64)
    b = np.asarray(vector_b, dtype=np.float64)

    denominator = (
        np.linalg.norm(a) * np.linalg.norm(b)
    )

    if denominator == 0:
        return 0.0

    return float(
        np.dot(a, b) / denominator
    )


def main():

    print("=" * 60)
    print("CareMate - Embedding Engine Test")
    print("=" * 60)

    start_time = perf_counter()

    try:

        engine = get_embeddings()

        print("\n[1] MODEL INFORMATION\n")

        for key, value in engine.get_model_info().items():
            print(f"{key}: {value}")

        print("\n[2] QUERY EMBEDDING TEST\n")

        query = (
            "Apa manfaat olahraga bagi kesehatan?"
        )

        query_vector = engine.embed_query(query)

        print(f"Query: {query}")
        print(f"Vector dimension: {len(query_vector)}")
        print(f"Sample vector: {query_vector[:5]}")
        print("Query embedding: BERHASIL")

        print("\n[3] DOCUMENT EMBEDDING TEST\n")

        texts = [
            (
                "Aktivitas fisik secara rutin "
                "membantu menjaga kesehatan tubuh."
            ),
            (
                "Olahraga dapat meningkatkan "
                "kesehatan jantung dan kebugaran."
            ),
            (
                "Python merupakan bahasa "
                "pemrograman komputer."
            ),
        ]

        vectors = engine.embed_documents(texts)

        print(f"Total texts: {len(texts)}")
        print(f"Total vectors: {len(vectors)}")

        for index, vector in enumerate(
            vectors, start=1
        ):
            print(
                f"Vector {index}: "
                f"{len(vector)} dimensi"
            )

        print("Document embedding: BERHASIL")

        print("\n[4] SEMANTIC SIMILARITY TEST\n")

        scores = [
            cosine_similarity(query_vector, vector)
            for vector in vectors
        ]

        for index, score in enumerate(scores):
            print(f"Text {index + 1}: {texts[index]}")
            print(f"Similarity: {score:.4f}\n")

        assert scores[0] > scores[2], (
            "Semantic similarity test gagal."
        )

        assert scores[1] > scores[2], (
            "Semantic similarity test gagal."
        )

        print("Semantic similarity: BERHASIL")

        print("\n[5] KNOWLEDGE BASE EMBEDDING TEST\n")

        documents = load_knowledge_base()

        chunks = split_documents(documents)

        if not chunks:
            raise ValueError(
                "Knowledge base tidak menghasilkan chunk."
            )

        sample_chunks = chunks[:3]

        sample_texts = [
            chunk.page_content
            for chunk in sample_chunks
        ]

        sample_vectors = engine.embed_documents(
            sample_texts
        )

        print(f"Total documents: {len(documents)}")
        print(f"Total available chunks: {len(chunks)}")
        print(f"Tested chunks: {len(sample_chunks)}")
        print(f"Generated vectors: {len(sample_vectors)}")

        assert len(sample_vectors) == len(sample_chunks)

        assert all(
            len(vector) == engine.dimension
            for vector in sample_vectors
        )

        print("Knowledge base embedding: BERHASIL")

        print("\n[6] FINAL VALIDATION\n")

        print("Query embedding: BERHASIL")
        print("Document embedding: BERHASIL")
        print("Semantic similarity: BERHASIL")
        print("Knowledge base embedding: BERHASIL")

        elapsed = perf_counter() - start_time

        print(f"\nTotal processing time: {elapsed:.2f} detik")

        print("\n" + "=" * 60)
        print("EMBEDDING ENGINE TEST BERHASIL")
        print("=" * 60)

    except Exception as error:

        print("\nEMBEDDING ENGINE TEST GAGAL")
        print(f"Jenis error: {type(error).__name__}")
        print(f"Detail: {error}")

        raise SystemExit(1)


if __name__ == "__main__":
    main()
