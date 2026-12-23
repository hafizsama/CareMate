"""
CareMate - LLM Integration Test.
"""

import sys
import time
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))


from core.llm import GeminiLLM, LLMError


SYSTEM_INSTRUCTION = """
Kamu adalah CareMate, asisten edukasi kesehatan
berbasis kecerdasan buatan.

Aturan:
1. Gunakan bahasa Indonesia yang jelas dan profesional.
2. Berikan informasi kesehatan yang bersifat edukatif.
3. Jangan memberikan diagnosis medis pasti.
4. Jangan memberikan resep atau dosis obat personal.
5. Jangan mengarang fakta atau referensi.
6. Akui apabila informasi tidak diketahui.
7. Arahkan pengguna kepada tenaga kesehatan
   apabila membutuhkan pemeriksaan medis.
8. Untuk kondisi darurat, arahkan pengguna agar
   segera mencari bantuan medis darurat.
"""


def main():

    print("=" * 60)
    print("CareMate - LLM Integration Test")
    print("=" * 60)

    question = (
        "Apa manfaat tidur yang cukup "
        "bagi kesehatan tubuh manusia?"
    )

    print("\nPertanyaan:")
    print(question)

    print("\nMemproses respons AI...")

    try:

        llm = GeminiLLM()

        start_time = time.perf_counter()

        response = llm.generate_response(
            prompt=question,
            system_instruction=SYSTEM_INSTRUCTION,
        )

        elapsed_time = (
            time.perf_counter() - start_time
        )

        print("\n" + "=" * 60)
        print("RESPONS CAREMATE")
        print("=" * 60)

        print(response.text)

        print("\n" + "=" * 60)
        print("INFORMASI PENGUJIAN")
        print("=" * 60)

        print(f"Model: {response.model}")
        print(f"Fallback: {response.used_fallback}")
        print(f"Response time: {elapsed_time:.2f} detik")
        print(f"Response length: {len(response.text)} karakter")

        print("\nLLM INTEGRATION TEST BERHASIL")

    except LLMError as error:

        print("\nLLM INTEGRATION TEST GAGAL")
        print(f"Error: {error}")

        raise SystemExit(1)

    except Exception as error:

        print("\nTEST GAGAL")
        print(f"Jenis error: {type(error).__name__}")

        raise SystemExit(1)


if __name__ == "__main__":
    main()
