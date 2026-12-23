import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env", override=True)

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key or api_key in {
    "MASUKKAN_API_KEY_KAMU",
    "your_google_api_key_here",
}:
    raise RuntimeError("Google API Key tidak ditemukan.")


def main():
    print("=" * 55)
    print("CareMate - Gemini Model Discovery")
    print("=" * 55)

    try:
        client = genai.Client(api_key=api_key)
        models = list(client.models.list())

        print("\n[1] TEXT GENERATION MODELS\n")

        for model in models:
            actions = model.supported_actions or []

            if "generateContent" in actions:
                print(f"- {model.name}")

        print("\n[2] EMBEDDING MODELS\n")

        for model in models:
            actions = model.supported_actions or []

            if "embedContent" in actions:
                print(f"- {model.name}")

        print("\n" + "=" * 55)
        print(f"Total model terdeteksi: {len(models)}")
        print("MODEL DISCOVERY BERHASIL")
        print("=" * 55)

    except Exception as error:
        print("MODEL DISCOVERY GAGAL")
        print(f"Jenis error: {type(error).__name__}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
