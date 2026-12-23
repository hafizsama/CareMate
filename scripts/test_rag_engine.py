
import sys

from pathlib import Path
from time import perf_counter


ROOT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT_DIR))


from core.rag_engine import get_rag_engine


def main():

    print("=" * 65)
    print("CareMate - RAG Engine Integration Test")
    print("=" * 65)

    start_time = perf_counter()

    try:

        # 1. Initialization

        print("\n[1] INITIALIZING RAG ENGINE\n")

        engine = get_rag_engine(
            top_k=4,
            min_score=0.40,
            max_context_chars=6000,
        )

        print("RAG Engine initialization: BERHASIL")

        # 2. Integration testing

        print("\n[2] RAG QUESTION ANSWERING TEST\n")

        test_cases = [
            "Apa manfaat aktivitas fisik secara rutin?",
            "Bagaimana cara menjaga pola makan sehat?",
            "Apa risiko tekanan darah tinggi?",
        ]

        successful_tests = 0

        for index, question in enumerate(
            test_cases,
            start=1,
        ):

            print("=" * 65)
            print(f"TEST CASE {index}")
            print("=" * 65)

            print(f"\nPertanyaan:\n{question}")

            print("\nMemproses RAG response...")

            response = engine.ask(question)

            print("\nRESPONS CAREMATE\n")

            print(response.answer)

            print("\nREFERENSI PENDUKUNG\n")

            for source_index, source in enumerate(
                response.sources,
                start=1,
            ):

                print(
                    f"{source_index}. "
                    f"{source.get('title', '-')}"
                )

                print(
                    f"   Source: "
                    f"{source.get('source', '-')}"
                )

                print(
                    f"   Category: "
                    f"{source.get('category', '-')}"
                )

                print(
                    f"   Similarity: "
                    f"{source.get('score', 0)}"
                )

            print("\nINFORMASI PENGUJIAN\n")

            print(f"Model: {response.model}")

            print(
                f"Fallback: {response.used_fallback}"
            )

            print(
                f"Has context: {response.has_context}"
            )

            print(
                f"Context supplied: "
                f"{response.is_grounded}"
            )

            print(
                f"Retrieved chunks: "
                f"{response.retrieved_chunks}"
            )

            print(
                f"Best similarity: "
                f"{response.best_score:.4f}"
            )

            print(
                f"Retrieval time: "
                f"{response.retrieval_time:.2f} detik"
            )

            print(
                f"Generation time: "
                f"{response.generation_time:.2f} detik"
            )

            print(
                f"Total response time: "
                f"{response.total_time:.2f} detik"
            )

            print(
                f"Response length: "
                f"{len(response.answer)} karakter"
            )

            assert response.answer.strip()

            assert response.has_context

            assert response.is_grounded

            assert response.sources

            assert response.model

            assert response.retrieved_chunks > 0

            assert response.disclaimer

            successful_tests += 1

            print("\nRAG integration: BERHASIL")

        # 3. Response serialization

        print("\n[3] RESPONSE SERIALIZATION TEST\n")

        response_data = response.to_dict()

        required_fields = [
            "question",
            "answer",
            "sources",
            "model",
            "has_context",
            "retrieved_chunks",
            "total_time",
            "disclaimer",
        ]

        for field in required_fields:

            assert field in response_data

            print(f"{field}: VALID")

        print("\nResponse serialization: BERHASIL")

        # 4. Empty question validation

        print("\n[4] EMPTY QUESTION VALIDATION\n")

        try:

            engine.ask("   ")

        except ValueError:

            print("Empty question validation: BERHASIL")

        else:

            raise AssertionError(
                "Pertanyaan kosong seharusnya ditolak."
            )

        # 5. No context handling

        print("\n[5] NO CONTEXT HANDLING TEST\n")

        strict_engine = get_rag_engine(
            top_k=4,
            min_score=1.0,
            max_context_chars=1,
        )

        no_context = strict_engine.ask(
            "Informasi kesehatan umum"
        )

        assert not no_context.has_context

        assert not no_context.is_grounded

        assert not no_context.sources

        assert no_context.answer.strip()

        assert no_context.model == ""

        assert no_context.generation_time == 0.0

        print(no_context.answer)

        print("\nNo context handling: BERHASIL")

        # 6. Final validation

        print("\n[6] FINAL VALIDATION\n")

        assert successful_tests == len(test_cases)

        total_time = perf_counter() - start_time

        print(
            f"Successful RAG tests: "
            f"{successful_tests}/{len(test_cases)}"
        )

        print("Response serialization: BERHASIL")

        print("Empty question validation: BERHASIL")

        print("No context handling: BERHASIL")

        print(
            f"Total processing time: "
            f"{total_time:.2f} detik"
        )

        print("\n" + "=" * 65)

        print("RAG ENGINE INTEGRATION TEST BERHASIL")

        print("=" * 65)

    except Exception as error:

        print("\nRAG ENGINE INTEGRATION TEST GAGAL")

        print(f"Jenis error: {type(error).__name__}")

        print(f"Detail: {error}")

        raise SystemExit(1)


if __name__ == "__main__":
    main()
