from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from time import perf_counter
from typing import Any, Dict, List, Optional
from uuid import uuid4

from core.rag_engine import (
    CareMateRAGEngine,
    get_rag_engine,
)


# ==================================================
# CONSTANTS
# ==================================================

MEDICAL_DISCLAIMER = (
    "Informasi ini bersifat edukatif dan tidak "
    "menggantikan diagnosis, pengobatan, atau "
    "konsultasi dengan tenaga kesehatan profesional."
)


# ==================================================
# CHAT SERVICE RESPONSE
# ==================================================

@dataclass
class ChatServiceResponse:
    """Representasi respons dari Chat Service."""

    success: bool

    question: str = ""

    answer: str = ""

    sources: List[Dict[str, Any]] = field(
        default_factory=list
    )

    metadata: Dict[str, Any] = field(
        default_factory=dict
    )

    error: Optional[str] = None

    error_type: Optional[str] = None

    disclaimer: str = MEDICAL_DISCLAIMER

    response_id: str = field(
        default_factory=lambda: str(uuid4())
    )

    timestamp: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )

    processing_time: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Mengubah respons menjadi dictionary."""

        return {
            "success": self.success,
            "question": self.question,
            "answer": self.answer,
            "sources": deepcopy(self.sources),
            "metadata": deepcopy(self.metadata),
            "error": self.error,
            "error_type": self.error_type,
            "disclaimer": self.disclaimer,
            "response_id": self.response_id,
            "timestamp": self.timestamp,
            "processing_time": self.processing_time,
        }


# ==================================================
# CHAT SERVICE
# ==================================================

class ChatService:
    """Service layer untuk percakapan CareMate."""

    def __init__(
        self,
        engine: Optional[CareMateRAGEngine] = None,
        max_history: int = 50,
    ):

        if max_history < 1:
            raise ValueError(
                "max_history minimal 1."
            )

        self.engine = (
            engine
            if engine is not None
            else get_rag_engine()
        )

        self.session_id = str(uuid4())

        self.max_history = max_history

        self.memory_enabled = False

        self._history: List[
            Dict[str, Any]
        ] = []

        self._created_at = datetime.now(
            timezone.utc
        ).isoformat()

        self._total_requests = 0

        self._successful_requests = 0

        self._failed_requests = 0

    # ==============================================
    # PROPERTIES
    # ==============================================

    @property
    def history_count(self) -> int:
        """Jumlah pesan dalam riwayat."""

        return len(self._history)

    @property
    def turn_count(self) -> int:
        """Jumlah pasangan percakapan."""

        return self.history_count // 2

    @property
    def is_empty(self) -> bool:
        """Memeriksa apakah riwayat kosong."""

        return not self._history

    # ==============================================
    # INPUT VALIDATION
    # ==============================================

    def _validate_question(
        self,
        question: str,
    ) -> str:
        """Memvalidasi pertanyaan pengguna."""

        if not isinstance(question, str):

            raise TypeError(
                "Pertanyaan harus berupa string."
            )

        question = question.strip()

        if not question:

            raise ValueError(
                "Pertanyaan tidak boleh kosong."
            )

        if len(question) > 4000:

            raise ValueError(
                "Pertanyaan maksimal 4000 karakter."
            )

        return question

    # ==============================================
    # MEMORY MANAGEMENT
    # ==============================================

    def set_memory_enabled(
        self,
        enabled: bool,
    ) -> None:
        """Mengatur persetujuan penggunaan memory."""

        if not isinstance(enabled, bool):

            raise TypeError(
                "Status memory harus berupa boolean."
            )

        if not enabled:

            self.engine.clear_memory()

        self.memory_enabled = enabled

    def get_memory_info(
        self,
    ) -> Dict[str, Any]:
        """Mengambil informasi memory."""

        return {
            "enabled": self.memory_enabled,
            **self.engine.memory.get_info(),
        }

    # ==============================================
    # CHAT HISTORY
    # ==============================================

    def _trim_history(self) -> None:
        """Membatasi jumlah riwayat percakapan."""

        max_messages = self.max_history * 2

        while len(self._history) > max_messages:

            del self._history[:2]

    def _append_history(
        self,
        response: ChatServiceResponse,
    ) -> None:
        """Menyimpan percakapan dalam sesi."""

        if not response.success:
            return

        user_message = {
            "message_id": str(uuid4()),
            "role": "user",
            "content": response.question,
            "timestamp": response.timestamp,
        }

        assistant_message = {
            "message_id": response.response_id,
            "role": "assistant",
            "content": response.answer,
            "sources": deepcopy(response.sources),
            "metadata": deepcopy(response.metadata),
            "disclaimer": response.disclaimer,
            "timestamp": response.timestamp,
        }

        self._history.extend([
            user_message,
            assistant_message,
        ])

        self._trim_history()

    def get_history(
        self,
    ) -> List[Dict[str, Any]]:
        """Mengambil salinan riwayat percakapan."""

        return deepcopy(self._history)

    def get_recent_history(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Mengambil pesan terbaru."""

        if limit < 1:

            raise ValueError(
                "Limit minimal 1."
            )

        return deepcopy(
            self._history[-limit:]
        )

    # ==============================================
    # ERROR HANDLING
    # ==============================================

    def _build_error_response(
        self,
        question: str,
        error: Exception,
        start_time: float,
        validation_error: bool = False,
    ) -> ChatServiceResponse:
        """Menyusun respons ketika terjadi error."""

        if validation_error:

            message = str(error)

        else:

            message = (
                "Maaf, CareMate sedang mengalami "
                "kendala dalam memproses pertanyaan. "
                "Silakan coba kembali beberapa saat "
                "lagi.\n\n"
                "Jika Anda mengalami kondisi darurat, "
                "segera cari pertolongan medis."
            )

        return ChatServiceResponse(
            success=False,
            question=question,
            answer=message,
            error=message,
            error_type=type(error).__name__,
            processing_time=round(
                perf_counter() - start_time,
                4,
            ),
        )

    # ==============================================
    # CHAT PROCESSING
    # ==============================================

    def send_message(
        self,
        question: str,
        *,
        remember: Optional[bool] = None,
    ) -> ChatServiceResponse:
        """Memproses pertanyaan melalui RAG Engine."""

        start_time = perf_counter()

        self._total_requests += 1

        safe_question = (
            question
            if isinstance(question, str)
            else ""
        )

        # 1. Input validation

        try:

            question = self._validate_question(
                question
            )

            if remember is not None:

                if not isinstance(remember, bool):

                    raise TypeError(
                        "remember harus berupa boolean."
                    )

        except (TypeError, ValueError) as error:

            self._failed_requests += 1

            return self._build_error_response(
                question=safe_question,
                error=error,
                start_time=start_time,
                validation_error=True,
            )

        # 2. Memory consent

        effective_remember = (
            self.memory_enabled
            and remember is not False
        )

        # 3. RAG processing

        try:

            rag_response = self.engine.ask(
                question,
                remember=effective_remember,
            )

            response_data = rag_response.to_dict()

            # 4. Extract response metadata

            excluded_fields = {
                "question",
                "answer",
                "sources",
                "disclaimer",
            }

            metadata = {
                key: deepcopy(value)
                for key, value in response_data.items()
                if key not in excluded_fields
            }

            metadata["memory_enabled"] = (
                self.memory_enabled
            )

            metadata["remember_requested"] = (
                effective_remember
            )

            metadata["session_id"] = (
                self.session_id
            )

            # 5. Build service response

            response = ChatServiceResponse(
                success=True,
                question=question,
                answer=rag_response.answer,
                sources=deepcopy(
                    rag_response.sources
                ),
                metadata=metadata,
                disclaimer=rag_response.disclaimer,
                processing_time=round(
                    perf_counter() - start_time,
                    4,
                ),
            )

            # 6. Update chat history

            self._append_history(response)

            self._successful_requests += 1

            return response

        except Exception as error:

            self._failed_requests += 1

            return self._build_error_response(
                question=question,
                error=error,
                start_time=start_time,
            )

    # ==============================================
    # CLEAR AND RESET
    # ==============================================

    def clear_history(self) -> None:
        """Menghapus riwayat dan memory percakapan."""

        self.engine.clear_memory()

        self._history.clear()

    def reset_session(self) -> None:
        """Memulai sesi percakapan baru."""

        self.engine.reset_memory()

        self._history.clear()

        self.session_id = str(uuid4())

        self.memory_enabled = False

        self._created_at = datetime.now(
            timezone.utc
        ).isoformat()

        self._total_requests = 0

        self._successful_requests = 0

        self._failed_requests = 0

    # ==============================================
    # STATISTICS
    # ==============================================

    def get_statistics(
        self,
    ) -> Dict[str, Any]:
        """Mengambil statistik sesi."""

        success_rate = 0.0

        if self._total_requests > 0:

            success_rate = (
                self._successful_requests
                / self._total_requests
                * 100
            )

        return {
            "total_requests": self._total_requests,
            "successful_requests": (
                self._successful_requests
            ),
            "failed_requests": self._failed_requests,
            "success_rate": round(
                success_rate,
                2,
            ),
            "history_count": self.history_count,
            "turn_count": self.turn_count,
        }

    # ==============================================
    # SERVICE INFORMATION
    # ==============================================

    def get_info(
        self,
    ) -> Dict[str, Any]:
        """Mengambil informasi Chat Service."""

        return {
            "service": "CareMate Chat Service",
            "session_id": self.session_id,
            "created_at": self._created_at,
            "memory_enabled": self.memory_enabled,
            "max_history": self.max_history,
            "persistent_storage": False,
            "memory": self.get_memory_info(),
            "statistics": self.get_statistics(),
            "engine": self.engine.get_info(),
            "disclaimer": MEDICAL_DISCLAIMER,
        }


# ==================================================
# FACTORY
# ==================================================

def get_chat_service(
    engine: Optional[CareMateRAGEngine] = None,
    max_history: int = 50,
) -> ChatService:
    """Factory untuk CareMate Chat Service."""

    return ChatService(
        engine=engine,
        max_history=max_history,
    )