"""
CareMate - Gemini API Debugging.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env", override=True)

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise RuntimeError("API Key tidak ditemukan.")


client = genai.Client(api_key=api_key)


MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
]


def test_model(model):

    print("\n" + "=" * 55)
    print(f"Testing model: {model}")
    print("=" * 55)

    try:

        response = client.models.generate_content(
            model=model,
            contents="Jawab singkat: Apa itu kesehatan?",
        )

        if response.text and response.text.strip():
            print("STATUS: BERHASIL")
            print(f"Respons: {response.text}")
            return True

        print("STATUS: RESPONS KOSONG")
        return False

    except errors.APIError as error:

        print("STATUS: GAGAL")
        print(f"Error code: {getattr(error, 'code', None)}")
        print(f"Error status: {getattr(error, 'status', None)}")

        message = str(getattr(error, "message", ""))

        print("Error message:")
        print(message.replace(api_key, "[REDACTED]"))

        return False

    except Exception as error:

        print("STATUS: GAGAL")
        print(f"Error type: {type(error).__name__}")

        return False


def main():

    print("=" * 55)
    print("CareMate - Gemini API Diagnostics")
    print("=" * 55)

    results = {}

    for model in MODELS:
        results[model] = test_model(model)

    print("\n" + "=" * 55)
    print("RINGKASAN HASIL PENGUJIAN")
    print("=" * 55)

    for model, success in results.items():

        status = "BERHASIL" if success else "GAGAL"

        print(f"{model}: {status}")


if __name__ == "__main__":
    main()
