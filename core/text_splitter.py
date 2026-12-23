
from typing import List
from hashlib import sha256

from langchain_core.documents import Document
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)

from config import CHUNK_SIZE, CHUNK_OVERLAP


def create_text_splitter() -> RecursiveCharacterTextSplitter:
    """Membuat konfigurasi text splitter CareMate."""

    return RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=[
            "\n## ",
            "\n### ",
            "\n\n",
            "\n",
            ". ",
            " ",
            "",
        ],
        add_start_index=True,
    )


def split_documents(
    documents: List[Document],
) -> List[Document]:
    """Membagi dokumen menjadi chunks."""

    if not documents:
        return []

    splitter = create_text_splitter()

    chunks = splitter.split_documents(documents)

    for index, chunk in enumerate(chunks):

        source = chunk.metadata.get(
            "source", "unknown"
        )

        page = chunk.metadata.get("page", 1)

        start_index = chunk.metadata.get(
            "start_index", 0
        )

        identifier = (
            f"{source}:{page}:{start_index}:"
            f"{chunk.page_content}"
        )

        chunk_id = sha256(
            identifier.encode("utf-8")
        ).hexdigest()[:24]

        chunk.metadata.update({
            "chunk_id": chunk_id,
            "chunk_index": index,
            "chunk_length": len(chunk.page_content),
        })

    return chunks


def get_chunk_statistics(
    chunks: List[Document],
) -> dict:
    """Menghasilkan statistik hasil chunking."""

    if not chunks:
        return {
            "total_chunks": 0,
            "total_characters": 0,
            "average_chunk_length": 0,
            "min_chunk_length": 0,
            "max_chunk_length": 0,
        }

    lengths = [
        len(chunk.page_content)
        for chunk in chunks
    ]

    return {
        "total_chunks": len(chunks),
        "total_characters": sum(lengths),
        "average_chunk_length": round(
            sum(lengths) / len(lengths), 2
        ),
        "min_chunk_length": min(lengths),
        "max_chunk_length": max(lengths),
    }
