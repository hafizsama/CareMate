import json
import sys

from pathlib import Path
from time import perf_counter
from unittest.mock import patch


# ==================================================
# PROJECT PATH
# ==================================================

ROOT_DIR = Path(__file__).resolve().parents[1]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


from services.chat_service import (
    ChatService,
    ChatServiceResponse,
    get_chat_service,
)


# ==================================================
# TEST UTILITIES
# ==================================================

def validate(condition, message):
    """Memastikan kondisi pengujian terpenuhi."""

    if not condition:
        raise AssertionError(message)


def print_section(number, title):
    """Menampilkan judul pengujian."""

    print("\n" + "=" * 65)
    print(f"[{number:02d}] {title}")
    print("=" * 65)


# ==================================================
# MAIN TEST
# ==================================================

def main():

    start_time = perf_counter()

    results = []

    total_tests = 18

    def passed(name):

        results.append(name)

        print("STATUS: BERHASIL")

    print("=" * 65)
    print("CAREMATE CHAT SERVICE TEST")
    print("=" * 65)

    try:

        # ==========================================
        # 01. INITIAL SERVICE STATE
        # ==========================================

        print_section(
            1,
            "INITIAL SERVICE STATE",
        )

        service = get_chat_service()

        validate(
            isinstance(service, ChatService),
            "Chat Service tidak valid.",
        )

        validate(
            service.is_empty,
            "Riwayat awal harus kosong.",
        )

        validate(
            service.history_count == 0,
            "History count awal harus 0.",
        )

        validate(
            service.turn_count == 0,
            "Turn count awal harus 0.",
        )

        validate(
            service.memory_enabled is False,
            "Memory harus nonaktif secara default.",
        )

        print(f"Session ID: {service.session_id}")
        print(f"History count: {service.history_count}")
        print(f"Memory enabled: {service.memory_enabled}")

        passed("Initial service state")

        # ==========================================
        # 02. NORMAL HEALTH QUESTION
        # ==========================================

        print_section(
            2,
            "NORMAL HEALTH QUESTION",
        )

        question = (
            "Apa itu diabetes dan apa saja "
            "faktor risikonya?"
        )

        response = service.send_message(question)

        validate(
            isinstance(response, ChatServiceResponse),
            "Tipe respons tidak valid.",
        )

        validate(
            response.success,
            response.error or "Pertanyaan gagal diproses.",
        )

        validate(
            bool(response.answer.strip()),
            "Jawaban tidak boleh kosong.",
        )

        validate(
            response.question == question,
            "Pertanyaan pada respons tidak sesuai.",
        )

        print(f"Question: {question}")
        print(f"\nAnswer:\n{response.answer}")
        print(f"\nProcessing time: {response.processing_time} detik")

        passed("Normal health question")

        # ==========================================
        # 03. RESPONSE METADATA
        # ==========================================

        print_section(
            3,
            "RESPONSE METADATA",
        )

        required_metadata = (
            "model",
            "has_context",
            "retrieved_chunks",
            "retrieval_time",
            "generation_time",
            "memory_enabled",
            "remember_requested",
            "session_id",
        )

        for key in required_metadata:

            validate(
                key in response.metadata,
                f"Metadata {key} tidak ditemukan.",
            )

            print(f"{key}: {response.metadata[key]}")

        validate(
            response.metadata["session_id"]
            == service.session_id,
            "Session ID metadata tidak sesuai.",
        )

        passed("Response metadata")

        # ==========================================
        # 04. SOURCE MANAGEMENT
        # ==========================================

        print_section(
            4,
            "SOURCE MANAGEMENT",
        )

        validate(
            isinstance(response.sources, list),
            "Sources harus berupa list.",
        )

        validate(
            response.metadata["has_context"],
            "Konteks diabetes tidak ditemukan.",
        )

        validate(
            len(response.sources) > 0,
            "Referensi jawaban tidak ditemukan.",
        )

        for index, source in enumerate(
            response.sources,
            start=1,
        ):

            validate(
                isinstance(source, dict),
                "Format sumber tidak valid.",
            )

            print(f"\nSource {index}:")
            print(
                json.dumps(
                    source,
                    ensure_ascii=False,
                    indent=2,
                    default=str,
                )
            )

        passed("Source management")

        # ==========================================
        # 05. CHAT HISTORY
        # ==========================================

        print_section(
            5,
            "CHAT HISTORY",
        )

        history = service.get_history()

        validate(
            len(history) == 2,
            "Riwayat harus berisi dua pesan.",
        )

        validate(
            history[0]["role"] == "user",
            "Role pesan pertama tidak valid.",
        )

        validate(
            history[1]["role"] == "assistant",
            "Role pesan kedua tidak valid.",
        )

        validate(
            history[0]["content"] == question,
            "Isi riwayat pengguna tidak sesuai.",
        )

        validate(
            history[1]["content"] == response.answer,
            "Isi riwayat assistant tidak sesuai.",
        )

        validate(
            service.turn_count == 1,
            "Turn count tidak sesuai.",
        )

        # Memastikan riwayat yang dikembalikan
        # tidak mengubah data internal service.

        history.clear()

        validate(
            service.history_count == 2,
            "Riwayat internal ikut berubah.",
        )

        print(f"History count: {service.history_count}")
        print(f"Turn count: {service.turn_count}")

        passed("Chat history")

        # ==========================================
        # 06. MEMORY DISABLED BY DEFAULT
        # ==========================================

        print_section(
            6,
            "MEMORY DISABLED BY DEFAULT",
        )

        memory_info = service.get_memory_info()

        validate(
            memory_info["enabled"] is False,
            "Memory seharusnya belum aktif.",
        )

        validate(
            memory_info["message_count"] == 0,
            "Memory menyimpan pesan tanpa persetujuan.",
        )

        validate(
            response.metadata["remember_requested"]
            is False,
            "Permintaan memory tidak sesuai.",
        )

        print(f"Memory enabled: {memory_info['enabled']}")
        print(f"Memory messages: {memory_info['message_count']}")

        passed("Memory disabled by default")

        # ==========================================
        # 07. MEMORY CONSENT
        # ==========================================

        print_section(
            7,
            "MEMORY CONSENT",
        )

        service.set_memory_enabled(True)

        validate(
            service.memory_enabled,
            "Memory gagal diaktifkan.",
        )

        memory_response = service.send_message(
            "Apa itu hipertensi?",
            remember=True,
        )

        validate(
            memory_response.success,
            memory_response.error or "Pertanyaan gagal.",
        )

        memory_info = service.get_memory_info()

        validate(
            memory_info["message_count"] == 2,
            "Percakapan tidak tersimpan dalam memory.",
        )

        validate(
            memory_info["turn_count"] == 1,
            "Jumlah memory turn tidak sesuai.",
        )

        print(f"Memory enabled: {memory_info['enabled']}")
        print(f"Memory messages: {memory_info['message_count']}")

        passed("Memory consent")

        # ==========================================
        # 08. FOLLOW-UP QUESTION
        # ==========================================

        print_section(
            8,
            "FOLLOW-UP QUESTION",
        )

        follow_up = service.send_message(
            "Apa saja gejalanya?",
            remember=True,
        )

        validate(
            follow_up.success,
            follow_up.error or "Follow-up gagal.",
        )

        validate(
            bool(follow_up.answer.strip()),
            "Jawaban follow-up kosong.",
        )

        validate(
            follow_up.metadata.get("has_context", False),
            "Konteks follow-up tidak ditemukan.",
        )

        validate(
            service.get_memory_info()["turn_count"] == 2,
            "Memory follow-up tidak tersimpan.",
        )

        validate(
            "hipertensi" in follow_up.answer.lower()
            or "tekanan darah" in follow_up.answer.lower(),
            "Jawaban tidak sesuai topik hipertensi.",
        )

        print(f"Question: {follow_up.question}")
        print(f"\nAnswer:\n{follow_up.answer}")

        passed("Follow-up question")

        # ==========================================
        # 09. PER-MESSAGE MEMORY CONTROL
        # ==========================================

        print_section(
            9,
            "PER-MESSAGE MEMORY CONTROL",
        )

        before_count = (
            service.get_memory_info()["message_count"]
        )

        private_response = service.send_message(
            "Apa manfaat tidur yang cukup?",
            remember=False,
        )

        validate(
            private_response.success,
            private_response.error or "Pertanyaan gagal.",
        )

        after_count = (
            service.get_memory_info()["message_count"]
        )

        validate(
            before_count == after_count,
            "Pesan tanpa persetujuan masuk ke memory.",
        )

        validate(
            private_response.metadata[
                "remember_requested"
            ] is False,
            "Status remember tidak sesuai.",
        )

        print(f"Memory before: {before_count}")
        print(f"Memory after: {after_count}")

        passed("Per-message memory control")

        # ==========================================
        # 10. MEDICAL SAFETY INTEGRATION
        # ==========================================

        print_section(
            10,
            "MEDICAL SAFETY INTEGRATION",
        )

        emergency_response = service.send_message(
            "Saya mengalami nyeri dada hebat "
            "dan sesak napas.",
            remember=False,
        )

        validate(
            emergency_response.success,
            emergency_response.error
            or "Safety response gagal.",
        )

        emergency_answer = (
            emergency_response.answer.lower()
        )

        emergency_keywords = (
            "igd",
            "darurat",
            "ambulans",
            "pertolongan medis",
        )

        validate(
            any(
                keyword in emergency_answer
                for keyword in emergency_keywords
            ),
            "Arahan kondisi darurat tidak ditemukan.",
        )

        validate(
            bool(emergency_response.disclaimer),
            "Medical disclaimer tidak tersedia.",
        )

        print(f"Question: {emergency_response.question}")
        print(f"\nSafety response:\n{emergency_response.answer}")
        print(f"\nDisclaimer:\n{emergency_response.disclaimer}")

        passed("Medical safety integration")

        # ==========================================
        # 11. EMPTY QUESTION VALIDATION
        # ==========================================

        print_section(
            11,
            "EMPTY QUESTION VALIDATION",
        )

        before_history = service.history_count

        for empty_question in ("", "   ", "\n"):

            empty_response = service.send_message(
                empty_question
            )

            validate(
                empty_response.success is False,
                "Pertanyaan kosong diterima.",
            )

            validate(
                empty_response.error_type == "ValueError",
                "Tipe error tidak sesuai.",
            )

        validate(
            service.history_count == before_history,
            "Pertanyaan kosong masuk ke riwayat.",
        )

        print("Empty question rejected.")

        passed("Empty question validation")

        # ==========================================
        # 12. INVALID INPUT VALIDATION
        # ==========================================

        print_section(
            12,
            "INVALID INPUT VALIDATION",
        )

        invalid_inputs = (
            None,
            123,
            [],
            {},
        )

        for invalid_input in invalid_inputs:

            invalid_response = service.send_message(
                invalid_input
            )

            validate(
                invalid_response.success is False,
                "Input tidak valid diterima.",
            )

            validate(
                invalid_response.error_type == "TypeError",
                "Tipe error tidak sesuai.",
            )

            print(
                f"Rejected: {type(invalid_input).__name__}"
            )

        invalid_remember = service.send_message(
            "Apa itu diabetes?",
            remember="yes",
        )

        validate(
            invalid_remember.success is False,
            "Parameter remember tidak valid diterima.",
        )

        validate(
            invalid_remember.error_type == "TypeError",
            "Validasi remember tidak sesuai.",
        )

        passed("Invalid input validation")

        # ==========================================
        # 13. MAXIMUM QUESTION LENGTH
        # ==========================================

        print_section(
            13,
            "MAXIMUM QUESTION LENGTH",
        )

        long_question = "a" * 4001

        long_response = service.send_message(
            long_question
        )

        validate(
            long_response.success is False,
            "Pertanyaan terlalu panjang diterima.",
        )

        validate(
            long_response.error_type == "ValueError",
            "Tipe error panjang pertanyaan tidak sesuai.",
        )

        print(f"Input length: {len(long_question)}")
        print(f"Error: {long_response.error}")

        passed("Maximum question length")

        # ==========================================
        # 14. ERROR HANDLING
        # ==========================================

        print_section(
            14,
            "ERROR HANDLING",
        )

        before_history = service.history_count

        with patch.object(
            service.engine,
            "ask",
            side_effect=RuntimeError(
                "SIMULATED_INTERNAL_API_ERROR"
            ),
        ):

            error_response = service.send_message(
                "Apa manfaat aktivitas fisik?"
            )

        validate(
            error_response.success is False,
            "Kegagalan API tidak ditangani.",
        )

        validate(
            error_response.error_type == "RuntimeError",
            "Tipe error tidak sesuai.",
        )

        validate(
            "SIMULATED_INTERNAL_API_ERROR"
            not in error_response.answer,
            "Detail internal error bocor ke pengguna.",
        )

        validate(
            service.history_count == before_history,
            "Respons gagal masuk ke riwayat.",
        )

        print(f"Error type: {error_response.error_type}")
        print(f"User message: {error_response.answer}")

        passed("Error handling")

        # ==========================================
        # 15. HISTORY LIMIT
        # ==========================================

        print_section(
            15,
            "HISTORY LIMIT",
        )

        limited_service = get_chat_service(
            max_history=2,
        )

        # Menggunakan simulasi respons agar tidak
        # menambah penggunaan Gemini API.

        simulated_response = (
            ChatServiceResponse(
                success=True,
                question="Pertanyaan simulasi",
                answer="Jawaban simulasi",
            )
        )

        with patch.object(
            limited_service.engine,
            "ask",
        ) as mocked_ask:

            from unittest.mock import Mock

            rag_result = Mock()

            rag_result.answer = (
                simulated_response.answer
            )

            rag_result.sources = []

            rag_result.disclaimer = (
                simulated_response.disclaimer
            )

            rag_result.to_dict.return_value = {
                "question": simulated_response.question,
                "answer": simulated_response.answer,
                "sources": [],
                "disclaimer": simulated_response.disclaimer,
                "model": "mock-test",
                "has_context": False,
            }

            mocked_ask.return_value = rag_result

            for index in range(3):

                result = limited_service.send_message(
                    f"Pertanyaan simulasi {index + 1}"
                )

                validate(
                    result.success,
                    "Simulasi history gagal.",
                )

        validate(
            limited_service.turn_count == 2,
            "Batas history tidak diterapkan.",
        )

        validate(
            limited_service.history_count == 4,
            "Jumlah history tidak sesuai.",
        )

        limited_history = (
            limited_service.get_history()
        )

        validate(
            limited_history[0]["content"]
            == "Pertanyaan simulasi 2",
            "Riwayat paling lama tidak dihapus.",
        )

        print(f"Maximum turns: {limited_service.max_history}")
        print(f"Stored turns: {limited_service.turn_count}")
        print(f"Stored messages: {limited_service.history_count}")

        passed("History limit")

        # ==========================================
        # 16. SESSION ISOLATION
        # ==========================================

        print_section(
            16,
            "SESSION ISOLATION",
        )

        second_service = get_chat_service()

        validate(
            service.session_id
            != second_service.session_id,
            "Session ID tidak terisolasi.",
        )

        validate(
            second_service.history_count == 0,
            "Riwayat sesi lain ikut terbawa.",
        )

        validate(
            second_service.get_memory_info()[
                "message_count"
            ] == 0,
            "Memory sesi lain ikut terbawa.",
        )

        validate(
            second_service.memory_enabled is False,
            "Persetujuan memory sesi lain ikut terbawa.",
        )

        print(f"Session A: {service.session_id}")
        print(f"Session B: {second_service.session_id}")
        print("Session isolation: VALID")

        passed("Session isolation")

        # ==========================================
        # 17. CLEAR HISTORY AND RESET SESSION
        # ==========================================

        print_section(
            17,
            "CLEAR HISTORY AND RESET SESSION",
        )

        old_session_id = service.session_id

        old_memory_session_id = (
            service.get_memory_info()["session_id"]
        )

        service.clear_history()

        validate(
            service.history_count == 0,
            "Riwayat gagal dihapus.",
        )

        validate(
            service.get_memory_info()[
                "message_count"
            ] == 0,
            "Memory gagal dihapus.",
        )

        validate(
            service.session_id == old_session_id,
            "Clear history mengubah session ID.",
        )

        service.reset_session()

        validate(
            service.session_id != old_session_id,
            "Reset tidak menghasilkan sesi baru.",
        )

        validate(
            service.get_memory_info()["session_id"]
            != old_memory_session_id,
            "Memory session tidak diperbarui.",
        )

        validate(
            service.memory_enabled is False,
            "Memory consent tidak direset.",
        )

        validate(
            service.get_statistics()[
                "total_requests"
            ] == 0,
            "Statistik tidak direset.",
        )

        print("Clear history: BERHASIL")
        print("Reset session: BERHASIL")
        print(f"New session: {service.session_id}")

        passed("Clear history and reset session")

        # ==========================================
        # 18. SERIALIZATION AND STATISTICS
        # ==========================================

        print_section(
            18,
            "SERIALIZATION AND STATISTICS",
        )

        serialized_response = response.to_dict()

        required_fields = (
            "success",
            "question",
            "answer",
            "sources",
            "metadata",
            "error",
            "error_type",
            "disclaimer",
            "response_id",
            "timestamp",
            "processing_time",
        )

        for key in required_fields:

            validate(
                key in serialized_response,
                f"Field {key} tidak ditemukan.",
            )

            print(f"{key}: VALID")

        json.dumps(
            serialized_response,
            ensure_ascii=False,
        )

        statistics = limited_service.get_statistics()

        validate(
            statistics["total_requests"] == 3,
            "Total requests tidak sesuai.",
        )

        validate(
            statistics["successful_requests"] == 3,
            "Successful requests tidak sesuai.",
        )

        validate(
            statistics["failed_requests"] == 0,
            "Failed requests tidak sesuai.",
        )

        validate(
            statistics["success_rate"] == 100.0,
            "Success rate tidak sesuai.",
        )

        info = service.get_info()

        validate(
            info["service"] == "CareMate Chat Service",
            "Informasi service tidak sesuai.",
        )

        validate(
            info["persistent_storage"] is False,
            "Konfigurasi penyimpanan tidak sesuai.",
        )

        print("\nStatistics:")

        print(
            json.dumps(
                statistics,
                indent=2,
                ensure_ascii=False,
            )
        )

        print("\nSerialization: BERHASIL")
        print("Service information: BERHASIL")

        passed("Serialization and statistics")

        # ==========================================
        # FINAL VALIDATION
        # ==========================================

        elapsed_time = perf_counter() - start_time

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

        print(
            f"\nSuccessful tests: "
            f"{len(results)}/{total_tests}"
        )

        print(
            f"Total processing time: "
            f"{elapsed_time:.4f} detik"
        )

        validate(
            len(results) == total_tests,
            "Tidak semua pengujian berhasil.",
        )

        print("\n" + "=" * 65)
        print("CHAT SERVICE TEST BERHASIL")
        print("=" * 65)

    except Exception as error:

        print("\n" + "=" * 65)
        print("CHAT SERVICE TEST GAGAL")
        print("=" * 65)

        print(
            f"Successful tests: "
            f"{len(results)}/{total_tests}"
        )

        print(
            f"Jenis error: "
            f"{type(error).__name__}"
        )

        print(f"Detail: {error}")

        print("=" * 65)

        raise SystemExit(1)


if __name__ == "__main__":
    main()