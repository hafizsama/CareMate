
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List
from uuid import uuid4
from core.topic_detector import get_topic_detector


@dataclass(frozen=True)
class ConversationMessage:
    """Representasi pesan dalam percakapan CareMate."""

    role: str

    content: str

    timestamp: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )

    message_id: str = field(
        default_factory=lambda: str(uuid4())
    )

    def to_dict(self) -> Dict[str, Any]:
        """Mengubah pesan menjadi dictionary."""

        return {
            "message_id": self.message_id,
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp,
        }


class ConversationMemory:
    """Pengelolaan riwayat percakapan CareMate."""

    VALID_ROLES = {"user", "assistant"}

    def __init__(
        self,
        max_turns: int = 10,
        max_context_chars: int = 6000,
        max_message_chars: int = 12000,
    ):

        if max_turns < 1:
            raise ValueError(
                "max_turns minimal 1."
            )

        if max_context_chars < 1:
            raise ValueError(
                "max_context_chars minimal 1."
            )

        if max_message_chars < 1:
            raise ValueError(
                "max_message_chars minimal 1."
            )

        self.session_id = str(uuid4())

        self.max_turns = max_turns

        self.max_context_chars = max_context_chars

        self.max_message_chars = max_message_chars

        self.topic_detector = get_topic_detector()

        self._messages: List[
            ConversationMessage
        ] = []

    @property
    def message_count(self) -> int:
        """Jumlah pesan yang tersimpan."""

        return len(self._messages)

    @property
    def turn_count(self) -> int:
        """Jumlah pasangan percakapan."""

        return self.message_count // 2

    @property
    def is_empty(self) -> bool:
        """Memeriksa apakah memory kosong."""

        return not self._messages

    def _validate_content(
        self,
        content: str,
    ) -> str:
        """Memvalidasi isi pesan."""

        if not isinstance(content, str):
            raise TypeError(
                "Isi pesan harus berupa string."
            )

        content = content.strip()

        if not content:
            raise ValueError(
                "Isi pesan tidak boleh kosong."
            )

        if len(content) > self.max_message_chars:
            raise ValueError(
                "Isi pesan melebihi batas karakter."
            )

        return content

    def _trim_history(self) -> None:
        """Menghapus percakapan paling lama."""

        max_messages = self.max_turns * 2

        while len(self._messages) > max_messages:

            del self._messages[:2]

    def add_turn(
        self,
        question: str,
        answer: str,
        *,
        approved: bool = False,
    ) -> bool:
        """Menyimpan pasangan percakapan yang disetujui."""

        if approved is not True:
            return False

        question = self._validate_content(
            question
        )

        answer = self._validate_content(
            answer
        )

        user_message = ConversationMessage(
            role="user",
            content=question,
        )

        assistant_message = ConversationMessage(
            role="assistant",
            content=answer,
        )

        self._messages.extend([
            user_message,
            assistant_message,
        ])

        self._trim_history()

        return True

    def get_messages(
        self,
    ) -> List[ConversationMessage]:
        """Mengambil salinan daftar pesan."""

        return list(self._messages)

    def get_history(
        self,
    ) -> List[Dict[str, Any]]:
        """Mengambil riwayat dalam format dictionary."""

        return [
            message.to_dict()
            for message in self._messages
        ]

    def get_recent_messages(
        self,
        limit: int = 6,
    ) -> List[ConversationMessage]:
        """Mengambil sejumlah pesan terbaru."""

        if limit < 1:
            raise ValueError(
                "Limit minimal 1."
            )

        return list(
            self._messages[-limit:]
        )

    def get_last_user_message(self) -> str:
        """Mengambil pertanyaan pengguna terakhir."""

        for message in reversed(self._messages):

            if message.role == "user":
                return message.content

        return ""

    def get_last_assistant_message(self) -> str:
        """Mengambil jawaban CareMate terakhir."""

        for message in reversed(self._messages):

            if message.role == "assistant":
                return message.content

        return ""

    def get_context(
        self,
        max_turns: int = 3,
    ) -> str:
        """Menyusun konteks percakapan terbaru."""

        if max_turns < 1:
            raise ValueError(
                "max_turns minimal 1."
            )

        if self.is_empty:
            return ""

        messages = self._messages[
            -(max_turns * 2):
        ]

        blocks = []

        remaining = self.max_context_chars

        for index in range(
            len(messages) - 2,
            -1,
            -2,
        ):

            user_message = messages[index]

            assistant_message = messages[
                index + 1
            ]

            block = (
                f"Pengguna: {user_message.content}\n"
                f"CareMate: {assistant_message.content}"
            )

            separator_length = 2 if blocks else 0

            required = len(block) + separator_length

            if required > remaining:
                break

            blocks.insert(0, block)

            remaining -= required

        return "\n\n".join(blocks)

    def is_follow_up(
        self,
        question: str,
    ) -> bool:
        """Mendeteksi kemungkinan pertanyaan lanjutan."""
        import re

        question = self._validate_content(question).lower()

        if self.is_empty:
            return False

        normalized = " ".join(question.split())
        normalized = normalized.rstrip("?.! ")

        follow_up_patterns = (
            "apa saja gejalanya",
            "apa gejalanya",
            "apa penyebabnya",
            "apa saja penyebabnya",
            "apa manfaatnya",
            "apa saja manfaatnya",
            "apa risikonya",
            "apa faktor risikonya",
            "apa saja faktor risikonya",
            "apa dampaknya",
            "apa saja dampaknya",
            "apa akibatnya",
            "apa efeknya",
            "bagaimana cara mencegahnya",
            "bagaimana pencegahannya",
            "bagaimana mengatasinya",
            "bagaimana cara mengatasinya",
            "bagaimana cara melakukannya",
            "bagaimana dengan itu",
            "apakah itu",
            "apakah berbahaya",
            "apakah itu berbahaya",
            "apakah aman",
            "jelaskan lebih lanjut",
            "jelaskan lebih detail",
            "jelaskan lagi",
            "maksudnya apa",
            "contohnya apa",
            "apa contohnya",
            "berikan contohnya",
            "lalu bagaimana",
            "terus bagaimana",
            "kenapa begitu",
            "mengapa demikian",
            "berapa lama",
            "berapa banyak",
            "apa yang harus dilakukan",
        )

        if normalized in follow_up_patterns:
            return True

        reference_patterns = (
            r"\bhal tersebut\b",
            r"\bhal itu\b",
            r"\bkondisi tersebut\b",
            r"\bkondisi itu\b",
            r"\bmasalah tersebut\b",
            r"\bmasalah itu\b",
            r"\bgejala tersebut\b",
            r"\bgejala itu\b",
            r"\bpenyakit tersebut\b",
            r"\bpenyakit itu\b",
            r"\bkebiasaan tersebut\b",
            r"\bkebiasaan itu\b",
            r"\btopik tersebut\b",
            r"\byang tadi\b",
            r"\byang sebelumnya\b",
            r"\byang sudah dijelaskan\b",
        )

        if any(
            re.search(pattern, normalized)
            for pattern in reference_patterns
        ):
            return True

        continuation_patterns = (
            r"^(apa|apakah|bagaimana|mengapa|kenapa)\s+"
            r"(saja\s+)?"
            r"(dampaknya|akibatnya|efeknya|risikonya|"
            r"manfaatnya|penyebabnya|gejalanya|"
            r"pencegahannya|komplikasinya|pengobatannya|"
            r"penanganannya|perawatannya|bahayanya|"
            r"tandanya|ciri-cirinya)\b",

            r"^bagaimana\s+(cara\s+)?"
            r"(mengatasinya|mencegahnya|melakukannya|"
            r"mengobatinya|menanganinya|mengendalikannya|"
            r"mengontrolnya|merawatnya|mendeteksinya)\b",

            r"^jelaskan\s+(lagi|lebih lanjut|lebih detail)\b",
        )

        return any(
            re.search(pattern, normalized)
            for pattern in continuation_patterns
        )

    def get_active_topics(self) -> List[str]:
        """Mengambil topik dari pertanyaan terakhir yang relevan."""

        for message in reversed(self._messages):

            if message.role != "user":
                continue

            topics = self.topic_detector.detect_topics(
                message.content
            )

            if topics:
                return topics

            if not self.is_follow_up(message.content):
                return []

        return []

    def resolve_topics(
        self,
        question: str,
    ) -> List[str]:
        """Menentukan topik untuk pertanyaan saat ini."""

        question = self._validate_content(question)

        explicit_topics = (
            self.topic_detector.detect_topics(question)
        )

        if explicit_topics:
            return explicit_topics

        if self.is_follow_up(question):
            return self.get_active_topics()

        return []

    def build_contextual_query(
        self,
        question: str,
    ) -> str:
        """Menyusun query berdasarkan topik aktif."""

        question = self._validate_content(question)

        explicit_topics = (
            self.topic_detector.detect_topics(question)
        )

        # Pertanyaan dengan topik eksplisit
        # tidak membawa topik percakapan sebelumnya.
        if explicit_topics:
            return question

        if not self.is_follow_up(question):
            return question

        active_topics = self.get_active_topics()

        if not active_topics:
            return question

        topic_labels = [
            self.topic_detector.get_topic_label(topic)
            for topic in active_topics
        ]

        topic_context = ", ".join(topic_labels)

        return (
            f"Topik aktif: {topic_context}\n"
            f"Pertanyaan lanjutan: {question}"
        )

    def clear(self) -> None:
        """Menghapus seluruh riwayat percakapan."""

        self._messages.clear()

    def reset(self) -> None:
        """Menghapus riwayat dan membuat sesi baru."""

        self.clear()

        self.session_id = str(uuid4())

    def get_info(self) -> Dict[str, Any]:
        """Mengambil informasi konfigurasi memory."""

        return {
            "session_id": self.session_id,
            "storage_type": "in_memory",
            "message_count": self.message_count,
            "turn_count": self.turn_count,
            "max_turns": self.max_turns,
            "max_context_chars": self.max_context_chars,
            "max_message_chars": self.max_message_chars,
            "is_empty": self.is_empty,
            "persistent_storage": False,
        }


def get_memory(
    max_turns: int = 10,
    max_context_chars: int = 6000,
    max_message_chars: int = 12000,
) -> ConversationMemory:
    """Factory untuk Conversation Memory."""

    return ConversationMemory(
        max_turns=max_turns,
        max_context_chars=max_context_chars,
        max_message_chars=max_message_chars,
    )
