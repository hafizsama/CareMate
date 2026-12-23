
import sys
import json

from pathlib import Path
from time import perf_counter


ROOT_DIR = Path(__file__).resolve().parents[1]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


from core.memory import get_memory


def check(condition, message):
    """Memvalidasi hasil pengujian."""

    if not condition:
        raise AssertionError(message)


def expect_error(error_type, callback):
    """Memastikan input tidak valid ditolak."""

    try:
        callback()

    except error_type:
        return

    raise AssertionError(
        f"Expected error: {error_type.__name__}"
    )


def main():

    start_time = perf_counter()

    results = []

    print("=" * 65)
    print("CareMate - Conversation Memory Testing")
    print("=" * 65)

    def passed(name):

        results.append(name)

        print(f"{name}: BERHASIL")


    try:

        # ==========================================
        # 1. INITIALIZATION
        # ==========================================

        print("\n[1] MEMORY INITIALIZATION")

        memory = get_memory()

        check(
            memory.is_empty,
            "Memory seharusnya kosong."
        )

        check(
            memory.message_count == 0,
            "Jumlah pesan awal tidak valid."
        )

        check(
            memory.turn_count == 0,
            "Jumlah turn awal tidak valid."
        )

        check(
            bool(memory.session_id),
            "Session ID tidak tersedia."
        )

        passed("Memory initialization")


        # ==========================================
        # 2. CONVERSATION STORAGE
        # ==========================================

        print("\n[2] CONVERSATION STORAGE")

        saved = memory.add_turn(
            question="Apa itu hipertensi?",
            answer=(
                "Hipertensi adalah kondisi tekanan "
                "darah yang meningkat secara menetap."
            ),
            approved=True,
        )

        check(
            saved is True,
            "Percakapan gagal disimpan."
        )

        check(
            memory.message_count == 2,
            "Jumlah pesan tidak sesuai."
        )

        check(
            memory.turn_count == 1,
            "Jumlah turn tidak sesuai."
        )

        messages = memory.get_messages()

        check(
            messages[0].role == "user",
            "Role pengguna tidak valid."
        )

        check(
            messages[1].role == "assistant",
            "Role assistant tidak valid."
        )

        passed("Conversation storage")


        # ==========================================
        # 3. HISTORY MANAGEMENT
        # ==========================================

        print("\n[3] HISTORY MANAGEMENT")

        history = memory.get_history()

        check(
            len(history) == 2,
            "Riwayat tidak sesuai."
        )

        check(
            memory.get_last_user_message()
            == "Apa itu hipertensi?",
            "Pesan pengguna terakhir tidak sesuai."
        )

        check(
            "Hipertensi" in
            memory.get_last_assistant_message(),
            "Jawaban terakhir tidak sesuai."
        )

        recent = memory.get_recent_messages(
            limit=1
        )

        check(
            len(recent) == 1,
            "Recent message tidak sesuai."
        )

        check(
            recent[0].role == "assistant",
            "Recent message role tidak sesuai."
        )

        # Memastikan salinan daftar tidak mengubah
        # riwayat asli.

        messages.clear()

        check(
            memory.message_count == 2,
            "Riwayat asli ikut berubah."
        )

        passed("History management")


        # ==========================================
        # 4. CONTEXT GENERATION
        # ==========================================

        print("\n[4] CONTEXT GENERATION")

        context = memory.get_context()

        print("\nGenerated context:")
        print(context)

        check(
            "Pengguna:" in context,
            "Konteks pengguna tidak ditemukan."
        )

        check(
            "CareMate:" in context,
            "Konteks assistant tidak ditemukan."
        )

        check(
            "hipertensi" in context.lower(),
            "Topik percakapan tidak ditemukan."
        )

        passed("Context generation")


        # ==========================================
        # 5. FOLLOW-UP DETECTION
        # ==========================================

        print("\n[5] FOLLOW-UP DETECTION")

        follow_up_questions = [
            "Apa saja gejalanya?",
            "Apa penyebabnya?",
            "Apa manfaatnya?",
            "Apa saja faktor risikonya?",
            "Bagaimana cara mencegahnya?",
            "Jelaskan lebih lanjut.",
        ]

        for question in follow_up_questions:

            detected = memory.is_follow_up(
                question
            )

            check(
                detected,
                f"Follow-up tidak terdeteksi: {question}"
            )

            print(f"{question}: DETECTED")

        check(
            not memory.is_follow_up(
                "Apa itu diabetes?"
            ),
            "Topik baru dianggap follow-up."
        )

        passed("Follow-up detection")


        # ==========================================
        # 6. CONTEXTUAL QUERY
        # ==========================================

        print("\n[6] CONTEXTUAL QUERY")

        query = memory.build_contextual_query(
            "Apa saja gejalanya?"
        )

        print("\nGenerated contextual query:")
        print(query)

        check(
            "hipertensi" in query.lower(),
            "Topik sebelumnya tidak ditemukan."
        )

        check(
            "Apa saja gejalanya?" in query,
            "Pertanyaan lanjutan tidak ditemukan."
        )

        new_question = "Apa itu diabetes?"

        check(
            memory.build_contextual_query(
                new_question
            ) == new_question,
            "Pertanyaan baru tidak boleh diubah."
        )

        passed("Contextual query")


        # ==========================================
        # 7. MULTI-TURN CONVERSATION
        # ==========================================

        print("\n[7] MULTI-TURN CONVERSATION")

        memory.add_turn(
            question="Apa saja gejalanya?",
            answer=(
                "Hipertensi sering kali tidak "
                "menimbulkan gejala."
            ),
            approved=True,
        )

        memory.add_turn(
            question="Apa penyebabnya?",
            answer=(
                "Hipertensi dapat dipengaruhi "
                "berbagai faktor risiko."
            ),
            approved=True,
        )

        check(
            memory.turn_count == 3,
            "Jumlah multi-turn tidak sesuai."
        )

        query = memory.build_contextual_query(
            "Bagaimana cara mencegahnya?"
        )

        print(query)

        check(
            memory.get_active_topics() == ["hypertension"],
            "Topik aktif hipertensi tidak dipertahankan."
        )

        check(
            "Topik aktif: Hipertensi" in query,
            "Konteks hipertensi tidak ditemukan."
        )

        check(
            "Bagaimana cara mencegahnya?" in query,
            "Pertanyaan lanjutan tidak dipertahankan."
        )

        memory.add_turn(
            question="Apa itu diabetes?",
            answer="Diabetes berkaitan dengan gula darah.",
            approved=True,
        )

        query = memory.build_contextual_query(
            "Apa saja gejalanya?"
        )

        check(
            memory.get_active_topics() == ["diabetes"],
            "Perubahan topik ke diabetes tidak terdeteksi."
        )

        check(
            "Topik aktif: Diabetes" in query,
            "Konteks diabetes tidak ditemukan."
        )

        check(
            "hipertensi" not in query.lower(),
            "Topik lama masih terbawa setelah topic switching."
        )

        check(
            "Apa saja gejalanya?" in query,
            "Pertanyaan lanjutan tidak dipertahankan."
        )

        passed("Multi-turn conversation")


        # ==========================================
        # 8. MEMORY TURN LIMIT
        # ==========================================

        print("\n[8] MEMORY TURN LIMIT")

        limited_memory = get_memory(
            max_turns=3
        )

        for index in range(1, 6):

            limited_memory.add_turn(
                question=f"Pertanyaan {index}",
                answer=f"Jawaban {index}",
                approved=True,
            )

        check(
            limited_memory.turn_count == 3,
            "Batas turn tidak diterapkan."
        )

        check(
            limited_memory.message_count == 6,
            "Batas pesan tidak diterapkan."
        )

        limited_history = (
            limited_memory.get_history()
        )

        check(
            limited_history[0]["content"]
            == "Pertanyaan 3",
            "Percakapan lama tidak terhapus."
        )

        print(
            f"Stored turns: "
            f"{limited_memory.turn_count}"
        )

        print(
            f"Stored messages: "
            f"{limited_memory.message_count}"
        )

        passed("Memory turn limit")


        # ==========================================
        # 9. CONTEXT SIZE LIMIT
        # ==========================================

        print("\n[9] CONTEXT SIZE LIMIT")

        small_memory = get_memory(
            max_context_chars=150
        )

        for index in range(3):

            small_memory.add_turn(
                question=f"Pertanyaan {index}",
                answer="A" * 50,
                approved=True,
            )

        limited_context = (
            small_memory.get_context()
        )

        check(
            len(limited_context) <= 150,
            "Batas konteks tidak diterapkan."
        )

        check(
            bool(limited_context),
            "Konteks seharusnya tidak kosong."
        )

        check(
            "Pertanyaan 2" in limited_context,
            "Percakapan terbaru tidak diprioritaskan."
        )

        print(
            f"Context length: "
            f"{len(limited_context)} karakter"
        )

        print("Maximum context: 150 karakter")

        passed("Context size limit")


        # ==========================================
        # 10. PRIVACY AND APPROVAL
        # ==========================================

        print("\n[10] PRIVACY AND APPROVAL")

        privacy_memory = get_memory()

        saved = privacy_memory.add_turn(
            question="Contoh pertanyaan diblokir.",
            answer="Contoh respons penolakan.",
            approved=False,
        )

        check(
            saved is False,
            "Pesan tanpa persetujuan tersimpan."
        )

        check(
            privacy_memory.is_empty,
            "Memory privasi tidak kosong."
        )

        saved = privacy_memory.add_turn(
            question="Contoh tanpa persetujuan.",
            answer="Contoh jawaban.",
        )

        check(
            saved is False,
            "Default approval tidak aman."
        )

        check(
            privacy_memory.message_count == 0,
            "Pesan tanpa approval ditemukan."
        )

        passed("Privacy and approval")


        # ==========================================
        # 11. SESSION ISOLATION
        # ==========================================

        print("\n[11] SESSION ISOLATION")

        session_a = get_memory()

        session_b = get_memory()

        session_a.add_turn(
            question="Apa itu hipertensi?",
            answer="Informasi edukasi hipertensi.",
            approved=True,
        )

        check(
            session_a.session_id
            != session_b.session_id,
            "Session ID tidak unik."
        )

        check(
            session_b.is_empty,
            "Riwayat bocor ke sesi lain."
        )

        check(
            session_b.get_context() == "",
            "Konteks sesi lain tidak kosong."
        )

        check(
            session_b.build_contextual_query(
                "Apa saja gejalanya?"
            ) == "Apa saja gejalanya?",
            "Sesi kosong menggunakan konteks lain."
        )

        passed("Session isolation")


        # ==========================================
        # 12. INPUT VALIDATION
        # ==========================================

        print("\n[12] INPUT VALIDATION")

        validation_memory = get_memory(
            max_message_chars=100
        )

        expect_error(
            ValueError,
            lambda: validation_memory.add_turn(
                question="",
                answer="Jawaban",
                approved=True,
            )
        )

        expect_error(
            ValueError,
            lambda: validation_memory.add_turn(
                question="Pertanyaan",
                answer="   ",
                approved=True,
            )
        )

        expect_error(
            TypeError,
            lambda: validation_memory.add_turn(
                question=123,
                answer="Jawaban",
                approved=True,
            )
        )

        expect_error(
            ValueError,
            lambda: validation_memory.add_turn(
                question="A" * 101,
                answer="Jawaban",
                approved=True,
            )
        )

        expect_error(
            ValueError,
            lambda: get_memory(max_turns=0)
        )

        expect_error(
            ValueError,
            lambda: get_memory(
                max_context_chars=0
            )
        )

        expect_error(
            ValueError,
            lambda: get_memory(
                max_message_chars=0
            )
        )

        expect_error(
            ValueError,
            lambda: validation_memory.get_context(
                max_turns=0
            )
        )

        expect_error(
            ValueError,
            lambda: validation_memory.get_recent_messages(
                limit=0
            )
        )

        check(
            validation_memory.is_empty,
            "Input tidak valid masuk ke memory."
        )

        passed("Input validation")


        # ==========================================
        # 13. CLEAR AND RESET
        # ==========================================

        print("\n[13] CLEAR AND RESET")

        old_session_id = session_a.session_id

        session_a.clear()

        check(
            session_a.is_empty,
            "Clear memory gagal."
        )

        check(
            session_a.session_id
            == old_session_id,
            "Clear mengubah session ID."
        )

        session_a.add_turn(
            question="Apa manfaat tidur?",
            answer="Tidur mendukung pemulihan tubuh.",
            approved=True,
        )

        session_a.reset()

        check(
            session_a.is_empty,
            "Reset memory gagal."
        )

        check(
            session_a.session_id
            != old_session_id,
            "Session ID tidak diperbarui."
        )

        passed("Clear and reset")


        # ==========================================
        # 14. SERIALIZATION
        # ==========================================

        print("\n[14] SERIALIZATION")

        history = memory.get_history()

        serialized = json.dumps(
            history,
            ensure_ascii=False,
        )

        restored = json.loads(
            serialized
        )

        required_fields = {
            "message_id",
            "role",
            "content",
            "timestamp",
        }

        check(
            len(restored) == memory.message_count,
            "Serialization count tidak sesuai."
        )

        for message in restored:

            check(
                required_fields.issubset(
                    message.keys()
                ),
                "Metadata pesan tidak lengkap."
            )

        message_ids = {
            message["message_id"]
            for message in restored
        }

        check(
            len(message_ids) == len(restored),
            "Message ID tidak unik."
        )

        passed("Serialization")


        # ==========================================
        # 15. MEMORY INFORMATION
        # ==========================================

        print("\n[15] MEMORY INFORMATION")

        info = memory.get_info()

        check(
            info["storage_type"] == "in_memory",
            "Storage type tidak valid."
        )

        check(
            info["persistent_storage"] is False,
            "Persistent storage tidak diharapkan."
        )

        check(
            info["message_count"]
            == memory.message_count,
            "Informasi message count tidak sesuai."
        )

        check(
            info["turn_count"]
            == memory.turn_count,
            "Informasi turn count tidak sesuai."
        )

        for key, value in info.items():

            print(f"{key}: {value}")

        passed("Memory information")


        # ==========================================
        # FINAL VALIDATION
        # ==========================================

        elapsed = perf_counter() - start_time

        print("\n" + "=" * 65)
        print("FINAL VALIDATION")
        print("=" * 65)

        for index, result in enumerate(
            results,
            start=1,
        ):

            print(
                f"{index:02d}. "
                f"{result}: BERHASIL"
            )

        check(
            len(results) == 15,
            "Jumlah pengujian tidak lengkap."
        )

        print(
            f"\nSuccessful tests: "
            f"{len(results)}/15"
        )

        print(
            f"Total processing time: "
            f"{elapsed:.4f} detik"
        )

        print("\n" + "=" * 65)
        print("CONVERSATION MEMORY TEST BERHASIL")
        print("=" * 65)

    except Exception as error:

        print("\n" + "=" * 65)
        print("CONVERSATION MEMORY TEST GAGAL")

        print(
            f"Successful tests: "
            f"{len(results)}/15"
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
