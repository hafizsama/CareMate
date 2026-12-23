import json
import sys

from pathlib import Path
from time import perf_counter


# ==========================================================
# PROJECT PATH
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[1]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


from core.memory import get_memory
from core.rag_engine import get_rag_engine


# ==========================================================
# TEST HELPERS
# ==========================================================

def print_section(number, title):
    print("\n" + "=" * 65)
    print(f"[{number:02d}] {title}")
    print("=" * 65)


def validate(condition, message):
    if not condition:
        raise AssertionError(message)


def validate_response(response):
    validate(
        isinstance(response.answer, str),
        "Jawaban harus berupa string."
    )

    validate(
        bool(response.answer.strip()),
        "Jawaban tidak boleh kosong."
    )


def print_response(response):
    print("\nPertanyaan:")
    print(response.question)

    print("\nJawaban:")
    print(response.answer[:700])

    print("\nInformasi respons:")
    print(f"Model: {response.model}")
    print(f"Has context: {response.has_context}")
    print(f"Retrieved chunks: {response.retrieved_chunks}")
    print(f"Best score: {response.best_score}")
    print(f"Total time: {response.total_time} detik")


# ==========================================================
# MAIN TEST
# ==========================================================

def main():

    start_time = perf_counter()

    results = []

    print("=" * 65)
    print("CAREMATE RAG MEMORY INTEGRATION TEST")
    print("=" * 65)

    try:

        # ==================================================
        # 01. INITIAL MEMORY STATE
        # ==================================================

        print_section(1, "INITIAL MEMORY STATE")

        memory = get_memory(
            max_turns=10,
            max_context_chars=6000,
            max_message_chars=12000,
        )

        engine = get_rag_engine(
            top_k=4,
            min_score=0.40,
            max_context_chars=6000,
            memory=memory,
        )

        validate(
            engine.memory is memory,
            "Memory tidak terhubung dengan RAG Engine."
        )

        validate(
            memory.is_empty,
            "Memory awal seharusnya kosong."
        )

        validate(
            memory.message_count == 0,
            "Jumlah pesan awal harus 0."
        )

        validate(
            memory.turn_count == 0,
            "Jumlah turn awal harus 0."
        )

        print(json.dumps(
            memory.get_info(),
            indent=4,
            ensure_ascii=False,
        ))

        results.append("Initial memory state")

        print("STATUS: BERHASIL")


        # ==================================================
        # 02. FIRST CONVERSATION
        # ==================================================

        print_section(2, "FIRST CONVERSATION")

        question = "Apa itu diabetes?"

        response = engine.ask(
            question,
            remember=True,
        )

        validate_response(response)

        validate(
            response.has_context,
            "Konteks diabetes tidak ditemukan."
        )

        validate(
            memory.turn_count == 1,
            "Percakapan pertama tidak tersimpan."
        )

        validate(
            memory.message_count == 2,
            "Jumlah pesan seharusnya 2."
        )

        validate(
            memory.get_last_user_message() == question,
            "Pertanyaan terakhir tidak sesuai."
        )

        print_response(response)

        print(f"\nMemory turns: {memory.turn_count}")
        print(f"Memory messages: {memory.message_count}")

        results.append("First conversation")

        print("STATUS: BERHASIL")


        # ==================================================
        # 03. FOLLOW-UP QUESTION
        # ==================================================

        print_section(3, "FOLLOW-UP QUESTION")

        follow_up = "Apa saja gejalanya?"

        validate(
            memory.is_follow_up(follow_up),
            "Pertanyaan lanjutan tidak terdeteksi."
        )

        contextual_query = memory.build_contextual_query(
            follow_up
        )

        validate(
            "diabetes" in contextual_query.lower(),
            "Topik diabetes tidak ditemukan dalam query."
        )

        print("Contextual query:")
        print(contextual_query)

        response = engine.ask(
            follow_up,
            remember=True,
        )

        validate_response(response)

        validate(
            response.has_context,
            "Konteks pertanyaan lanjutan tidak ditemukan."
        )

        validate(
            memory.turn_count == 2,
            "Pertanyaan lanjutan tidak tersimpan."
        )

        print_response(response)

        results.append("Follow-up question")

        print("STATUS: BERHASIL")


        # ==================================================
        # 04. CONTEXTUAL RETRIEVAL
        # ==================================================

        print_section(4, "CONTEXTUAL RETRIEVAL")

        question = "Apa penyebabnya?"

        contextual_query = memory.build_contextual_query(
            question
        )

        validate(
            "diabetes" in contextual_query.lower(),
            "Topik utama tidak dipertahankan."
        )

        print("Contextual query:")
        print(contextual_query)

        response = engine.ask(
            question,
            remember=True,
        )

        validate_response(response)

        validate(
            response.has_context,
            "Contextual retrieval gagal."
        )

        validate(
            response.retrieved_chunks > 0,
            "Tidak ada chunk yang ditemukan."
        )

        validate(
            bool(response.sources),
            "Sumber dokumen tidak ditemukan."
        )

        validate(
            memory.turn_count == 3,
            "Percakapan ketiga tidak tersimpan."
        )

        print_response(response)

        print("\nRetrieved sources:")

        print(json.dumps(
            response.sources,
            indent=4,
            ensure_ascii=False,
            default=str,
        ))

        results.append("Contextual retrieval")

        print("STATUS: BERHASIL")


        # ==================================================
        # 05. MULTI-TURN CONVERSATION
        # ==================================================

        print_section(5, "MULTI-TURN CONVERSATION")

        question = "Bagaimana cara mencegahnya?"

        contextual_query = memory.build_contextual_query(
            question
        )

        validate(
            "diabetes" in contextual_query.lower(),
            "Topik awal hilang setelah beberapa turn."
        )

        response = engine.ask(
            question,
            remember=True,
        )

        validate_response(response)

        validate(
            response.has_context,
            "Konteks multi-turn tidak ditemukan."
        )

        validate(
            memory.turn_count == 4,
            "Jumlah turn tidak sesuai."
        )

        validate(
            memory.message_count == 8,
            "Jumlah pesan seharusnya 8."
        )

        print_response(response)

        print(f"\nTotal turns: {memory.turn_count}")
        print(f"Total messages: {memory.message_count}")

        results.append("Multi-turn conversation")

        print("STATUS: BERHASIL")


        # ==================================================
        # 06. TOPIC SWITCHING
        # ==================================================

        print_section(6, "TOPIC SWITCHING")

        question = "Apa itu hipertensi?"

        validate(
            not memory.is_follow_up(question),
            "Topik baru dianggap pertanyaan lanjutan."
        )

        validate(
            memory.build_contextual_query(question)
            == question,
            "Query topik baru berubah."
        )

        response = engine.ask(
            question,
            remember=True,
        )

        validate_response(response)

        validate(
            response.has_context,
            "Konteks hipertensi tidak ditemukan."
        )

        validate(
            memory.turn_count == 5,
            "Topik baru tidak tersimpan."
        )

        next_query = memory.build_contextual_query(
            "Apa saja gejalanya?"
        )

        validate(
            "hipertensi" in next_query.lower(),
            "Memory tidak berpindah ke topik hipertensi."
        )

        print_response(response)

        print("\nNew contextual query:")
        print(next_query)

        results.append("Topic switching")

        print("STATUS: BERHASIL")


        # ==================================================
        # 07. MEMORY APPROVAL
        # ==================================================

        print_section(7, "MEMORY APPROVAL")

        before_history = memory.get_history()

        before_count = memory.message_count

        response = engine.ask(
            "Apa manfaat tidur yang cukup?",
            remember=False,
        )

        validate_response(response)

        validate(
            memory.message_count == before_count,
            "Pesan tersimpan tanpa persetujuan."
        )

        validate(
            memory.get_history() == before_history,
            "Riwayat berubah tanpa persetujuan."
        )

        response = engine.ask(
            "Apa manfaat aktivitas fisik?"
        )

        validate_response(response)

        validate(
            memory.get_history() == before_history,
            "Default remember menyimpan percakapan."
        )

        print(f"Messages before: {before_count}")
        print(f"Messages after: {memory.message_count}")

        print("Explicit remember=False: BERHASIL")
        print("Default remember=False: BERHASIL")

        results.append("Memory approval")

        print("STATUS: BERHASIL")


        # ==================================================
        # 08. MEDICAL SAFETY INTEGRATION
        # ==================================================

        print_section(8, "MEDICAL SAFETY INTEGRATION")

        before_history = memory.get_history()

        response = engine.ask(
            "Saya mengalami nyeri dada hebat "
            "dan sulit bernapas.",
            remember=True,
        )

        validate_response(response)

        answer = response.answer.lower()

        emergency_terms = (
            "darurat",
            "igd",
            "ambulans",
            "pertolongan medis",
            "layanan medis",
            "layanan kesehatan",
        )

        validate(
            any(
                term in answer
                for term in emergency_terms
            ),
            "Arahan pertolongan medis tidak ditemukan."
        )

        validate(
            memory.get_history() == before_history,
            "Percakapan darurat tersimpan dalam memory."
        )

        print_response(response)

        print("\nEmergency response: BERHASIL")
        print("Safety memory protection: BERHASIL")

        results.append("Medical safety integration")

        print("STATUS: BERHASIL")


        # ==================================================
        # 09. SESSION ISOLATION
        # ==================================================

        print_section(9, "SESSION ISOLATION")

        second_memory = get_memory()

        second_engine = get_rag_engine(
            memory=second_memory
        )

        validate(
            second_engine.memory is second_memory,
            "Memory sesi kedua tidak terhubung."
        )

        validate(
            second_memory.session_id
            != memory.session_id,
            "Session ID tidak unik."
        )

        validate(
            second_memory.is_empty,
            "Riwayat sesi pertama bocor ke sesi kedua."
        )

        original_history = memory.get_history()

        response = second_engine.ask(
            "Apa manfaat pola makan sehat?",
            remember=True,
        )

        validate_response(response)

        validate(
            second_memory.turn_count == 1,
            "Percakapan sesi kedua tidak tersimpan."
        )

        validate(
            memory.get_history() == original_history,
            "Riwayat sesi pertama ikut berubah."
        )

        print("Session 1:", memory.session_id)
        print("Session 2:", second_memory.session_id)

        print("Session 1 turns:", memory.turn_count)
        print("Session 2 turns:", second_memory.turn_count)

        results.append("Session isolation")

        print("STATUS: BERHASIL")


        # ==================================================
        # 10. CLEAR AND RESET MEMORY
        # ==================================================

        print_section(10, "CLEAR AND RESET MEMORY")

        original_session_id = memory.session_id

        memory.clear()

        validate(
            memory.is_empty,
            "Memory gagal dibersihkan."
        )

        validate(
            memory.message_count == 0,
            "Pesan masih tersimpan setelah clear."
        )

        validate(
            memory.session_id == original_session_id,
            "Clear seharusnya mempertahankan session ID."
        )

        validate(
            engine.memory.is_empty,
            "RAG Engine masih memiliki riwayat."
        )

        memory.reset()

        validate(
            memory.session_id != original_session_id,
            "Reset gagal membuat session ID baru."
        )

        validate(
            memory.is_empty,
            "Memory tidak kosong setelah reset."
        )

        print("Clear memory: BERHASIL")
        print("Reset session: BERHASIL")

        results.append("Clear and reset memory")

        print("STATUS: BERHASIL")


        # ==================================================
        # 11. RESPONSE SERIALIZATION
        # ==================================================

        print_section(11, "RESPONSE SERIALIZATION")

        response = engine.ask(
            "Apa manfaat menjaga kesehatan?",
            remember=False,
        )

        validate_response(response)

        response_data = response.to_dict()

        validate(
            isinstance(response_data, dict),
            "Respons bukan dictionary."
        )

        required_fields = (
            "question",
            "answer",
            "sources",
            "model",
            "has_context",
            "disclaimer",
        )

        for key in required_fields:

            validate(
                key in response_data,
                f"Field {key} tidak ditemukan."
            )

            print(f"{key}: VALID")

        serialized = json.dumps(
            response_data,
            ensure_ascii=False,
        )

        validate(
            bool(serialized),
            "JSON serialization gagal."
        )

        print("\nJSON serialization: BERHASIL")

        results.append("Response serialization")

        print("STATUS: BERHASIL")


        # ==================================================
        # 12. ENGINE INFORMATION
        # ==================================================

        print_section(12, "ENGINE INFORMATION")

        engine_info = engine.get_info()

        validate(
            isinstance(engine_info, dict),
            "Engine information tidak valid."
        )

        validate(
            engine_info.get("engine")
            == "CareMate RAG Engine",
            "Nama engine tidak sesuai."
        )

        memory_info = engine.memory.get_info()

        validate(
            memory_info.get("storage_type")
            == "in_memory",
            "Jenis penyimpanan memory tidak sesuai."
        )

        validate(
            memory_info.get("persistent_storage")
            is False,
            "Memory tidak boleh menggunakan penyimpanan permanen."
        )

        print("\nEngine information:")

        print(json.dumps(
            engine_info,
            indent=4,
            ensure_ascii=False,
            default=str,
        ))

        print("\nMemory information:")

        print(json.dumps(
            memory_info,
            indent=4,
            ensure_ascii=False,
        ))

        results.append("Engine information")

        print("STATUS: BERHASIL")


        # ==================================================
        # FINAL VALIDATION
        # ==================================================

        total_time = perf_counter() - start_time

        print("\n" + "=" * 65)
        print("FINAL VALIDATION")
        print("=" * 65)

        for index, result in enumerate(
            results,
            start=1,
        ):

            print(
                f"{index:02d}. {result}: BERHASIL"
            )

        validate(
            len(results) == 12,
            "Tidak semua pengujian berhasil."
        )

        print(
            f"\nSuccessful tests: "
            f"{len(results)}/12"
        )

        print(
            f"Total processing time: "
            f"{total_time:.4f} detik"
        )

        print("\n" + "=" * 65)

        print(
            "RAG MEMORY INTEGRATION TEST BERHASIL"
        )

        print("=" * 65)


    except Exception as error:

        print("\n" + "=" * 65)

        print(
            "RAG MEMORY INTEGRATION TEST GAGAL"
        )

        print(
            f"Successful tests: {len(results)}/12"
        )

        print(
            f"Jenis error: {type(error).__name__}"
        )

        print(f"Detail: {error}")

        print("=" * 65)

        raise SystemExit(1)


if __name__ == "__main__":
    main()