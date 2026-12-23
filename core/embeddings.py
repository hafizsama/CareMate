
from typing import List

from langchain_google_genai import GoogleGenerativeAIEmbeddings

from config import GOOGLE_API_KEY, EMBEDDING_MODEL


EMBEDDING_DIMENSION = 3072


class CareMateEmbeddings:
    """Embedding engine untuk sistem RAG CareMate."""

    def __init__(self):

        if not GOOGLE_API_KEY:
            raise ValueError(
                "Google API Key belum dikonfigurasi."
            )

        self.model_name = EMBEDDING_MODEL

        self.dimension = EMBEDDING_DIMENSION

        self.embedding_model = GoogleGenerativeAIEmbeddings(
            model=self.model_name,
            google_api_key=GOOGLE_API_KEY,
            output_dimensionality=self.dimension,
        )

    def embed_query(self, text: str) -> List[float]:
        """Mengubah pertanyaan pengguna menjadi vector."""

        if not isinstance(text, str) or not text.strip():
            raise ValueError(
                "Query tidak boleh kosong."
            )

        vector = self.embedding_model.embed_query(
            text.strip()
        )

        self.validate_vector(vector)

        return vector

    def embed_documents(
        self,
        texts: List[str],
    ) -> List[List[float]]:
        """Mengubah kumpulan dokumen menjadi vectors."""

        if not texts:
            return []

        if any(
            not isinstance(text, str)
            or not text.strip()
            for text in texts
        ):
            raise ValueError(
                "Dokumen tidak boleh kosong."
            )

        vectors = self.embedding_model.embed_documents(
            texts
        )

        if len(vectors) != len(texts):
            raise ValueError(
                "Jumlah vector tidak sesuai."
            )

        for vector in vectors:
            self.validate_vector(vector)

        return vectors

    def validate_vector(
        self,
        vector: List[float],
    ) -> None:
        """Memastikan dimensi dan nilai vector valid."""

        import math

        if len(vector) != self.dimension:
            raise ValueError(
                f"Dimensi vector tidak sesuai. "
                f"Expected: {self.dimension}, "
                f"Actual: {len(vector)}"
            )

        if not all(
            math.isfinite(value)
            for value in vector
        ):
            raise ValueError(
                "Vector mengandung nilai tidak valid."
            )

        if not any(vector):
            raise ValueError(
                "Vector tidak boleh seluruhnya nol."
            )

    def get_embedding_model(self):
        """Mengembalikan model embedding LangChain."""

        return self.embedding_model

    def get_model_info(self) -> dict:
        """Mengembalikan informasi embedding engine."""

        return {
            "provider": "Google Gemini",
            "model": self.model_name,
            "dimension": self.dimension,
        }


def get_embeddings() -> CareMateEmbeddings:
    """Factory untuk embedding engine CareMate."""

    return CareMateEmbeddings()
