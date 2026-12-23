
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from core.vector_store import get_vector_store


# ==========================================================
# RETRIEVAL DATA MODELS
# ==========================================================


@dataclass
class RetrievedChunk:
    """Representasi chunk hasil retrieval."""

    content: str
    score: float
    metadata: Dict[str, Any]


@dataclass
class RetrievalResult:
    """Representasi hasil retrieval CareMate."""

    query: str

    chunks: List[RetrievedChunk] = field(
        default_factory=list
    )

    sources: List[Dict[str, Any]] = field(
        default_factory=list
    )

    context: str = ""

    @property
    def has_context(self) -> bool:

        return bool(
            self.chunks and self.context.strip()
        )

    @property
    def total_chunks(self) -> int:

        return len(self.chunks)

    @property
    def best_score(self) -> float:

        if not self.chunks:
            return 0.0

        return max(
            chunk.score
            for chunk in self.chunks
        )


# ==========================================================
# CAREMATE SEMANTIC RETRIEVER
# ==========================================================


class CareMateRetriever:
    """Semantic retrieval engine untuk CareMate."""

    def __init__(
        self,
        top_k: int = 4,
        min_score: float = 0.40,
        max_context_chars: int = 6000,
    ):

        if top_k <= 0:
            raise ValueError(
                "top_k harus lebih dari 0."
            )

        if not -1 <= min_score <= 1:
            raise ValueError(
                "min_score harus berada antara -1 dan 1."
            )

        if max_context_chars <= 0:
            raise ValueError(
                "max_context_chars harus lebih dari 0."
            )

        self.top_k = top_k

        self.min_score = min_score

        self.max_context_chars = max_context_chars

        self.vector_store = get_vector_store()

        self.vector_store.load()

    # ======================================================
    # SEMANTIC RETRIEVAL
    # ======================================================

    def retrieve(
        self,
        query: str,
        categories: Optional[List[str]] = None,
    ) -> RetrievalResult:
        """Mengambil informasi yang relevan."""

        if not isinstance(query, str):
            raise TypeError(
                "Query harus berupa string."
            )

        query = query.strip()

        if not query:
            raise ValueError(
                "Query tidak boleh kosong."
            )

        raw_results = self.vector_store.search(
            query=query,
            top_k=self.top_k * 2,
            categories=categories,
        )

        chunks = []

        seen_chunks = set()

        for result in raw_results:

            document = result["document"]

            score = float(result["score"])

            if score < self.min_score:
                continue

            content = document.page_content.strip()

            if not content:
                continue

            metadata = dict(document.metadata)

            chunk_id = (
                metadata.get("chunk_id")
                or content
            )

            if chunk_id in seen_chunks:
                continue

            seen_chunks.add(chunk_id)

            chunks.append(
                RetrievedChunk(
                    content=content,
                    score=score,
                    metadata=metadata,
                )
            )

        chunks.sort(
            key=lambda chunk: chunk.score,
            reverse=True,
        )

        chunks = chunks[:self.top_k]

        context, included_chunks = (
            self._build_context(chunks)
        )

        sources = self._extract_sources(
            included_chunks
        )

        return RetrievalResult(
            query=query,
            chunks=included_chunks,
            sources=sources,
            context=context,
        )

    # ======================================================
    # DOCUMENT IDENTITY
    # ======================================================

    @staticmethod
    def _source_key(
        metadata: Dict[str, Any],
    ) -> Tuple[str, str]:
        """Menghasilkan identitas unik dokumen referensi."""

        source = metadata.get("source") or ""

        title = (
            metadata.get("title")
            or "Dokumen kesehatan"
        )

        return (
            str(source),
            str(title),
        )

    # ======================================================
    # DOCUMENT-LEVEL SOURCE EXTRACTION
    # ======================================================

    def _extract_sources(
        self,
        chunks: List[RetrievedChunk],
    ) -> List[Dict[str, Any]]:
        """Mengambil sumber unik dengan citation ID."""

        sources = []

        source_map = {}

        for chunk in chunks:

            metadata = chunk.metadata

            source_key = self._source_key(
                metadata
            )

            if source_key in source_map:

                existing = source_map[source_key]

                existing["chunk_count"] += 1

                existing["score"] = max(
                    existing["score"],
                    round(chunk.score, 4),
                )

                continue

            citation_id = len(sources) + 1

            source_data = {
                "citation_id": citation_id,

                "title": (
                    metadata.get("title")
                    or "Dokumen kesehatan"
                ),

                "source": (
                    metadata.get("source")
                    or ""
                ),

                "category": (
                    metadata.get("category")
                    or "general"
                ),

                "score": round(
                    chunk.score,
                    4,
                ),

                "chunk_count": 1,
            }

            source_map[source_key] = source_data

            sources.append(source_data)

        return sources

    # ======================================================
    # DOCUMENT-LEVEL CONTEXT BUILDER
    # ======================================================

    def _build_context(
        self,
        chunks: List[RetrievedChunk],
    ) -> Tuple[str, List[RetrievedChunk]]:
        """Menyusun konteks dengan citation ID konsisten."""

        sections = []

        included_chunks = []

        source_ids = {}

        total_length = 0

        for chunk in chunks:

            metadata = chunk.metadata

            source_key = self._source_key(
                metadata
            )

            citation_id = source_ids.get(
                source_key,
                len(source_ids) + 1,
            )

            title = (
                metadata.get("title")
                or "Dokumen kesehatan"
            )

            category = (
                metadata.get("category")
                or "general"
            )

            source = (
                metadata.get("source")
                or ""
            )

            section = (
                f"[DOKUMEN {citation_id}]\n"
                f"Judul: {title}\n"
                f"Kategori: {category}\n"
                f"Sumber: {source}\n"
                f"Similarity: {chunk.score:.4f}\n\n"
                f"{chunk.content}\n"
            )

            separator_length = (
                2 if sections else 0
            )

            if (
                total_length
                + len(section)
                + separator_length
                > self.max_context_chars
            ):
                break

            source_ids[source_key] = citation_id

            sections.append(section)

            included_chunks.append(chunk)

            total_length += (
                len(section)
                + separator_length
            )

        return (
            "\n\n".join(sections),
            included_chunks,
        )

    # ======================================================
    # RETRIEVER INFORMATION
    # ======================================================

    def get_info(self) -> Dict[str, Any]:
        """Informasi konfigurasi retriever."""

        return {
            "engine": "CareMate Semantic Retriever",

            "top_k": self.top_k,

            "min_score": self.min_score,

            "max_context_chars": self.max_context_chars,

            "vector_store": self.vector_store.get_info(),
        }


# ==========================================================
# RETRIEVER FACTORY
# ==========================================================


def get_retriever(
    top_k: int = 4,
    min_score: float = 0.40,
    max_context_chars: int = 6000,
) -> CareMateRetriever:
    """Factory untuk Semantic Retriever."""

    return CareMateRetriever(
        top_k=top_k,
        min_score=min_score,
        max_context_chars=max_context_chars,
    )
