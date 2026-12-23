
from core.rag_engine import get_rag_engine


def print_separator():
    print("\n" + "=" * 70)


def run_tests():

    engine = get_rag_engine()
    engine.clear_memory()

    passed = 0
    failed = 0

    def run_case(name, test_function):
        nonlocal passed, failed

        print_separator()
        print(name)
        print_separator()

        try:
            test_function()
            passed += 1
            print("\nSTATUS: PASSED")

        except Exception as error:
            failed += 1
            print(f"\nSTATUS: FAILED - {error}")

    def ask(question, remember=True):

        response = engine.ask(
            question,
            remember=remember,
        )

        categories = {
            source.get("category")
            for source in response.sources
        }

        print(f"Question       : {question}")
        print(f"Memory enabled : {remember}")
        print(f"Memory used    : {response.memory_used}")
        print(f"Memory saved   : {response.memory_saved}")
        print(f"Active topics  : {engine.memory.get_active_topics()}")
        print(f"Has context    : {response.has_context}")
        print(f"Grounded       : {response.is_grounded}")
        print(f"Safety checked : {response.safety_checked}")
        print(f"Is safe        : {response.is_safe}")
        print(f"Blocked        : {response.blocked}")
        print(f"Best score     : {response.best_score}")
        print(f"Total sources  : {len(response.sources)}")
        print(f"Categories     : {categories}")
        print(f"Total time     : {response.total_time} seconds")

        print("\nANSWER:")
        print(response.answer)

        return response, categories

    def validate_response(response, categories, expected):

        assert response.has_context, "Context not found"
        assert response.is_grounded, "Response is not grounded"
        assert response.safety_checked, "Safety not checked"
        assert response.is_safe, "Response did not pass safety checks"
        assert not response.blocked, "Response was blocked"

        assert categories == expected, (
            f"Expected {expected}, got {categories}"
        )

    # TEST 1
    def test_hypertension():

        engine.clear_memory()

        response, categories = ask(
            "Apa itu hipertensi?"
        )

        validate_response(
            response,
            categories,
            {"hypertension"},
        )

        assert response.memory_saved
        assert engine.memory.get_active_topics() == [
            "hypertension"
        ]

    # TEST 2
    def test_hypertension_followup():

        response, categories = ask(
            "Apa saja faktor risikonya?"
        )

        validate_response(
            response,
            categories,
            {"hypertension"},
        )

        assert response.memory_used

    # TEST 3
    def test_topic_switching():

        response, categories = ask(
            "Apa itu diabetes?"
        )

        validate_response(
            response,
            categories,
            {"diabetes"},
        )

        assert not response.memory_used
        assert response.memory_saved

        assert engine.memory.get_active_topics() == [
            "diabetes"
        ]

    # TEST 4
    def test_diabetes_followup():

        response, categories = ask(
            "Apa saja komplikasinya?"
        )

        validate_response(
            response,
            categories,
            {"diabetes"},
        )

        assert response.memory_used

    # TEST 5
    def test_multiple_topics():

        response, categories = ask(
            "Apa perbedaan diabetes dan hipertensi?"
        )

        validate_response(
            response,
            categories,
            {"diabetes", "hypertension"},
        )

    # TEST 6
    def test_memory_disabled():

        previous_topics = (
            engine.memory.get_active_topics().copy()
        )

        response, categories = ask(
            "Apa itu hipertensi?",
            remember=False,
        )

        validate_response(
            response,
            categories,
            {"hypertension"},
        )

        assert not response.memory_used
        assert not response.memory_saved

        assert (
            engine.memory.get_active_topics()
            == previous_topics
        )

    # TEST 7
    def test_ambiguous_question():

        response, categories = ask(
            "Apa saja komplikasinya?",
            remember=False,
        )

        assert not response.memory_used
        assert not response.memory_saved
        assert not response.has_context
        assert not response.sources
        assert not response.blocked

        assert "mohon sebutkan" in response.answer.lower()

    # TEST 8
    def test_clear_memory():

        engine.clear_memory()

        topics = engine.memory.get_active_topics()

        print(f"Active topics after clear: {topics}")

        assert topics == []

    run_case(
        "TEST 1 - Hypertension",
        test_hypertension,
    )

    run_case(
        "TEST 2 - Hypertension Follow-up",
        test_hypertension_followup,
    )

    run_case(
        "TEST 3 - Topic Switching",
        test_topic_switching,
    )

    run_case(
        "TEST 4 - Diabetes Follow-up",
        test_diabetes_followup,
    )

    run_case(
        "TEST 5 - Multiple Topics",
        test_multiple_topics,
    )

    run_case(
        "TEST 6 - Memory Disabled",
        test_memory_disabled,
    )

    run_case(
        "TEST 7 - Ambiguous Question",
        test_ambiguous_question,
    )

    run_case(
        "TEST 8 - Clear Memory",
        test_clear_memory,
    )

    print_separator()
    print("RAG ENGINE INTEGRATION TEST SUMMARY")
    print_separator()

    print(f"Total tests : {passed + failed}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    if failed == 0:
        print("\nALL RAG ENGINE INTEGRATION TESTS PASSED")
    else:
        print("\nSOME INTEGRATION TESTS FAILED")
        raise SystemExit(1)


if __name__ == "__main__":
    run_tests()
