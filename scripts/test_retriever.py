
import sys
import math

from pathlib import Path
from time import perf_counter


ROOT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT_DIR))


from core.retriever import get_retriever


def main():

    print("=" * 60)
    print("CareMate - Semantic Retriever Test")
    print("=" * 60)

    start_time = perf_counter()

    try:

        print("\n[1] INITIALIZING RETRIEVER\n")

        retriever = get_retriever(
            top_k=4,
            min_score=0.40,
            max_context_chars=6000,
        )

        info = retriever.get_info()

        for key, value in info.items():

            if key != "vector_store":
                print(f"{key}: {value}")

        print("Retriever initialization: BERHASIL")

        print("\n[2] RETRIEVAL TEST\n")

        test_cases = [
            (
                "Apa manfaat olahraga secara rutin?",
                "physical_activity",
            ),
            (
                "Bagaimana cara menjaga pola makan sehat?",
                "healthy_diet",
            ),
            (
                "Berapa jam waktu tidur yang ideal?",
                "sleep_health",
            ),
            (
                "Apa risiko tekanan darah tinggi?",
                "hypertension",
            ),
            (
                "Apa yang dimaksud dengan diabetes?",
                "diabetes",
            ),
        ]

        successful_tests = 0

        for index, test_case in enumerate(
            test_cases,
            start=1,
        ):

            query, expected_category = test_case

            print("-" * 60)
            print(f"Test case: {index}")
            print(f"Query: {query}")
            print(f"Expected: {expected_category}")

            query_start = perf_counter()

            result = retriever.retrieve(query)

            elapsed = perf_counter() - query_start

            print(f"\nRetrieved chunks: {result.total_chunks}")

            print(f"Best similarity: {result.best_score:.4f}")

            print(f"Context length: {len(result.context)}")

            print(f"Unique sources: {len(result.sources)}")

            print(f"Response time: {elapsed:.2f} detik")

            assert result.total_chunks <= retriever.top_k

            assert (
                len(result.context)
                <= retriever.max_context_chars
            )

            categories = []

            scores = []

            chunk_ids = []

            for rank, chunk in enumerate(
                result.chunks,
                start=1,
            ):

                category = chunk.metadata.get(
                    "category",
                    "unknown",
                )

                title = chunk.metadata.get(
                    "title",
                    "-",
                )

                chunk_id = (
                    chunk.metadata.get("chunk_id")
                    or chunk.content
                )

                categories.append(category)

                scores.append(chunk.score)

                chunk_ids.append(chunk_id)

                assert math.isfinite(chunk.score)

                assert chunk.score >= retriever.min_score

                print(f"\nResult {rank}")

                print(f"Title: {title}")

                print(f"Category: {category}")

                print(f"Score: {chunk.score:.4f}")

            assert scores == sorted(
                scores,
                reverse=True,
            )

            assert len(chunk_ids) == len(set(chunk_ids))

            if (
                result.has_context
                and expected_category in categories
                and result.sources
            ):

                successful_tests += 1

                print("\nRetrieval relevance: BERHASIL")

            else:

                print("\nRetrieval relevance: GAGAL")

        print("\n[3] CONTEXT BUILDER TEST\n")

        context_result = retriever.retrieve(
            "Apa manfaat tidur yang cukup?"
        )

        assert context_result.has_context

        assert "[DOKUMEN 1]" in context_result.context

        print(context_result.context[:1000])

        print("\nContext builder: BERHASIL")

        print("\n[4] SOURCE EXTRACTION TEST\n")

        assert context_result.sources

        for index, source in enumerate(
            context_result.sources,
            start=1,
        ):

            print(f"Source {index}")

            for key, value in source.items():

                print(f"- {key}: {value}")

        print("\nSource extraction: BERHASIL")

        print("\n[5] EMPTY QUERY VALIDATION\n")

        try:

            retriever.retrieve("   ")

        except ValueError:

            print("Empty query validation: BERHASIL")

        else:

            raise AssertionError(
                "Query kosong seharusnya ditolak."
            )

        print("\n[6] NO CONTEXT VALIDATION\n")

        strict_retriever = get_retriever(
            top_k=4,
            min_score=1.0,
            max_context_chars=1,
        )

        empty_result = strict_retriever.retrieve(
            "Informasi kesehatan umum"
        )

        assert not empty_result.has_context

        assert empty_result.total_chunks == 0

        assert not empty_result.sources

        print("No context handling: BERHASIL")

        print("\n[7] FINAL VALIDATION\n")

        print(
            f"Successful retrievals: "
            f"{successful_tests}/{len(test_cases)}"
        )

        assert successful_tests == len(test_cases), (
            "Sebagian hasil retrieval belum relevan."
        )

        total_time = perf_counter() - start_time

        print(
            f"Total processing time: "
            f"{total_time:.2f} detik"
        )

        print("\n" + "=" * 60)
        print("SEMANTIC RETRIEVER TEST BERHASIL")
        print("=" * 60)

    except Exception as error:

        print("\nSEMANTIC RETRIEVER TEST GAGAL")

        print(f"Jenis error: {type(error).__name__}")

        print(f"Detail: {error}")

        raise SystemExit(1)


if __name__ == "__main__":
    main()
