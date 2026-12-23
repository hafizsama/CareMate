
import sys
import math

from pathlib import Path
from time import perf_counter


ROOT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT_DIR))


from core.vector_store import get_vector_store


def main():

    print("=" * 60)
    print("CareMate - FAISS Vector Store Test")
    print("=" * 60)

    start_time = perf_counter()

    try:

        print("\n[1] LOADING VECTOR STORE\n")

        vector_store = get_vector_store()

        info = vector_store.load()

        for key, value in info.items():
            print(f"{key}: {value}")

        assert info["total_vectors"] > 0

        assert (
            info["total_vectors"]
            == info["total_documents"]
        )

        print("Vector store loading: BERHASIL")

        print("\n[2] SEMANTIC SEARCH TEST\n")

        test_queries = [
            (
                "Apa manfaat olahraga bagi kesehatan?",
                "physical_activity",
            ),
            (
                "Berapa lama waktu tidur yang ideal?",
                "sleep_health",
            ),
            (
                "Apa risiko tekanan darah tinggi?",
                "hypertension",
            ),
        ]

        successful_tests = 0

        for query, expected_category in test_queries:

            print("-" * 60)
            print(f"Query: {query}")
            print(f"Expected category: {expected_category}")

            search_start = perf_counter()

            results = vector_store.search(
                query=query,
                top_k=3,
            )

            search_time = (
                perf_counter() - search_start
            )

            if not results:
                raise ValueError(
                    "Pencarian tidak menghasilkan dokumen."
                )

            categories = []

            for rank, result in enumerate(
                results,
                start=1,
            ):

                document = result["document"]

                score = result["score"]

                category = document.metadata.get(
                    "category",
                    "unknown",
                )

                categories.append(category)

                assert math.isfinite(score)

                print(f"\nResult {rank}")

                print(
                    f"Title: "
                    f"{document.metadata.get('title', '-')}"
                )

                print(f"Category: {category}")
                print(f"Similarity: {score:.4f}")

                print(
                    f"Preview: "
                    f"{document.page_content[:150]}..."
                )

            scores = [
                result["score"]
                for result in results
            ]

            assert scores == sorted(
                scores,
                reverse=True,
            )

            if expected_category in categories:

                successful_tests += 1

                print("\nSearch relevance: BERHASIL")

            else:

                print("\nSearch relevance: GAGAL")

            print(
                f"Search time: "
                f"{search_time:.2f} detik"
            )

        print("\n[3] FINAL VALIDATION\n")

        print(
            f"Successful searches: "
            f"{successful_tests}/{len(test_queries)}"
        )

        assert successful_tests == len(test_queries), (
            "Sebagian hasil pencarian belum relevan."
        )

        elapsed = perf_counter() - start_time

        print(f"Total processing time: {elapsed:.2f} detik")

        print("\n" + "=" * 60)
        print("FAISS VECTOR STORE TEST BERHASIL")
        print("=" * 60)

    except Exception as error:

        print("\nFAISS VECTOR STORE TEST GAGAL")
        print(f"Jenis error: {type(error).__name__}")
        print(f"Detail: {error}")

        raise SystemExit(1)


if __name__ == "__main__":
    main()
