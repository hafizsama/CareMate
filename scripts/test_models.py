import sys
import time
from pathlib import Path

# Menambahkan root project ke Python path
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from google import genai
from google.genai import types

import config


def test_generation(client, model_name, label):
    print("\n" + "=" * 60)
    print(f"TEST: {label}")
    print(f"Model: {model_name}")
    print("=" * 60)

    try:
        start_time = time.perf_counter()

        response = client.models.generate_content(
            model=model_name,
            contents=(
                "Jelaskan manfaat aktivitas fisik "
                "bagi kesehatan dalam dua kalimat."
            ),
            config=types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=1024,
            ),
        )

        elapsed = time.perf_counter() - start_time

        if not response.text or not response.text.strip():
            raise ValueError("Respons model kosong.")

        print("STATUS: BERHASIL")
        print(f"Response time: {elapsed:.2f} detik")
        print(f"Respons: {response.text}")

        return True

    except Exception as error:
        print("STATUS: GAGAL")
        print(f"Jenis error: {type(error).__name__}")
        print(f"Error code: {getattr(error, 'code', '-')}")
        print(f"Error status: {getattr(error, 'status', '-')}")

        return False


def test_embedding(client):
    print("\n" + "=" * 60)
    print("TEST: EMBEDDING MODEL")
    print(f"Model: {config.EMBEDDING_MODEL}")
    print("=" * 60)

    try:
        start_time = time.perf_counter()

        response = client.models.embed_content(
            model=config.EMBEDDING_MODEL,
            contents=(
                "Tidur yang cukup membantu menjaga "
                "kesehatan fisik dan mental."
            ),
        )

        elapsed = time.perf_counter() - start_time

        if not response.embeddings:
            raise ValueError("Embedding tidak ditemukan.")

        vector = response.embeddings[0].values

        if not vector:
            raise ValueError("Vektor embedding kosong.")

        print("STATUS: BERHASIL")
        print(f"Response time: {elapsed:.2f} detik")
        print(f"Vector dimension: {len(vector)}")
        print("Sample vector:", vector[:5])

        return True

    except Exception as error:
        print("STATUS: GAGAL")
        print(f"Jenis error: {type(error).__name__}")
        print(f"Error code: {getattr(error, 'code', '-')}")
        print(f"Error status: {getattr(error, 'status', '-')}")

        return False


def main():
    print("=" * 60)
    print("CareMate - Final Gemini Model Testing")
    print("=" * 60)

    config.validate_config()

    client = genai.Client(
        api_key=config.GOOGLE_API_KEY
    )

    results = {
        "Primary LLM": test_generation(
            client,
            config.GEMINI_MODEL,
            "PRIMARY LLM",
        ),
        "Fallback LLM": test_generation(
            client,
            config.GEMINI_FALLBACK_MODEL,
            "FALLBACK LLM",
        ),
        "Embedding Model": test_embedding(client),
    }

    print("\n" + "=" * 60)
    print("RINGKASAN HASIL PENGUJIAN")
    print("=" * 60)

    for name, success in results.items():
        status = "BERHASIL" if success else "GAGAL"
        print(f"{name}: {status}")

    passed = sum(results.values())

    print(f"\nTotal berhasil: {passed}/{len(results)}")

    if all(results.values()):
        print("FINAL MODEL TEST BERHASIL")
    else:
        print("BEBERAPA MODEL MEMERLUKAN PEMERIKSAAN")
        raise SystemExit(1)

    print("=" * 60)


if __name__ == "__main__":
    main()
