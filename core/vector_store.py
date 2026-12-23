
import json
from pathlib import Path
from typing import List, Optional
import faiss
import numpy as np

from langchain_core.documents import Document

from core.embeddings import get_embeddings


ROOT_DIR = Path(__file__).resolve().parent.parent

VECTOR_STORE_DIR = ROOT_DIR / "data" / "vector_store"


class CareMateVectorStore:
    """FAISS vector storage engine untuk CareMate."""

    def __init__(self):

        self.embedding_engine = get_embeddings()

        self.dimension = self.embedding_engine.dimension

        self.index = None

        self.documents = []

        self.storage_path = VECTOR_STORE_DIR

    def build(self, documents: List[Document]):
        """Membangun FAISS index dari kumpulan dokumen."""

        if not documents:
            raise ValueError("Dokumen tidak tersedia.")

        texts = [
            document.page_content
            for document in documents
        ]

        vectors = self.embedding_engine.embed_documents(
            texts
        )

        matrix = np.ascontiguousarray(
            vectors,
            dtype=np.float32,
        )

        if matrix.shape != (
            len(documents),
            self.dimension,
        ):
            raise ValueError(
                "Dimensi embedding tidak sesuai."
            )

        # Normalisasi untuk cosine similarity.
        faiss.normalize_L2(matrix)

        self.index = faiss.IndexFlatIP(
            self.dimension
        )

        self.index.add(matrix)

        self.documents = list(documents)

        return self.get_info()

    def save(self):
        """Menyimpan index dan metadata ke penyimpanan lokal."""

        if self.index is None:
            raise RuntimeError(
                "Vector store belum dibangun."
            )

        self.storage_path.mkdir(
            parents=True,
            exist_ok=True,
        )

        index_path = (
            self.storage_path / "index.faiss"
        )

        documents_path = (
            self.storage_path / "documents.json"
        )

        faiss.write_index(
            self.index,
            str(index_path),
        )

        payload = {
            "model": self.embedding_engine.model_name,
            "dimension": self.dimension,
            "documents": [
                {
                    "page_content": document.page_content,
                    "metadata": document.metadata,
                }
                for document in self.documents
            ],
        }

        with documents_path.open(
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                payload,
                file,
                ensure_ascii=False,
                indent=2,
            )

        return self.storage_path

    def load(self):
        """Memuat vector store lokal."""

        index_path = (
            self.storage_path / "index.faiss"
        )

        documents_path = (
            self.storage_path / "documents.json"
        )

        if not index_path.exists():
            raise FileNotFoundError(
                "File index.faiss tidak ditemukan."
            )

        if not documents_path.exists():
            raise FileNotFoundError(
                "File documents.json tidak ditemukan."
            )

        with documents_path.open(
            "r",
            encoding="utf-8",
        ) as file:

            payload = json.load(file)

        if payload["model"] != self.embedding_engine.model_name:
            raise ValueError(
                "Model embedding berubah. "
                "Bangun ulang vector store."
            )

        if payload["dimension"] != self.dimension:
            raise ValueError(
                "Dimensi embedding tidak sesuai."
            )

        index = faiss.read_index(
            str(index_path)
        )

        documents = [
            Document(
                page_content=item["page_content"],
                metadata=item["metadata"],
            )
            for item in payload["documents"]
        ]

        if index.d != self.dimension:
            raise ValueError(
                "Dimensi FAISS index tidak sesuai."
            )

        if index.ntotal != len(documents):
            raise ValueError(
                "Jumlah vector dan dokumen tidak sesuai."
            )

        self.index = index

        self.documents = documents

        return self.get_info()

    
    def search(
        self,
        query: str,
        top_k: int = 4,
        categories: Optional[List[str]] = None,
    ):
        """Mencari dokumen dengan optional metadata filtering."""

        if self.index is None:
            raise RuntimeError(
                "Vector store belum tersedia."
            )

        if not isinstance(query, str) or not query.strip():
            raise ValueError(
                "Query tidak boleh kosong."
            )

        if top_k <= 0:
            raise ValueError(
                "top_k harus lebih dari 0."
            )

        if self.index.ntotal == 0:
            return []

        # Normalisasi kategori yang diizinkan.
        allowed_categories = None

        if categories is not None:

            allowed_categories = {
                category.strip().lower()
                for category in categories
                if isinstance(category, str)
                and category.strip()
            }

            if not allowed_categories:
                return []

            # Pastikan kategori tersedia di metadata.
            has_matching_documents = any(
                str(
                    document.metadata.get("category", "")
                ).strip().lower() in allowed_categories
                for document in self.documents
            )

            if not has_matching_documents:
                return []

        # Membuat embedding dari query.
        query_vector = (
            self.embedding_engine.embed_query(query)
        )

        matrix = np.ascontiguousarray(
            [query_vector],
            dtype=np.float32,
        )

        faiss.normalize_L2(matrix)

        # Jika filtering aktif, periksa seluruh kandidat
        # agar dokumen relevan tidak terlewat.
        search_k = (
            self.index.ntotal
            if allowed_categories is not None
            else min(top_k, self.index.ntotal)
        )

        scores, indices = self.index.search(
            matrix,
            search_k,
        )

        results = []

        for score, index in zip(
            scores[0],
            indices[0],
        ):

            if index < 0:
                continue

            document = self.documents[int(index)]

            category = str(
                document.metadata.get("category", "")
            ).strip().lower()

            # Metadata filtering.
            if (
                allowed_categories is not None
                and category not in allowed_categories
            ):
                continue

            results.append({
                "document": document,
                "score": float(score),
            })

            if len(results) >= top_k:
                break

        return results


    def get_info(self):
        """Informasi mengenai vector store."""

        return {
            "engine": "FAISS",
            "index_type": "IndexFlatIP",
            "similarity_metric": "cosine",
            "embedding_model": (
                self.embedding_engine.model_name
            ),
            "dimension": self.dimension,
            "total_vectors": (
                self.index.ntotal
                if self.index is not None
                else 0
            ),
            "total_documents": len(self.documents),
            "storage_path": str(self.storage_path),
        }


def get_vector_store():
    """Factory untuk vector store CareMate."""

    return CareMateVectorStore()
