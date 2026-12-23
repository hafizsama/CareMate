
"""
CareMate - Large Language Model Engine.

Handles communication with Google Gemini API,
bounded retries, request timeouts, response generation,
fallback mechanisms, and graceful error handling.
"""

import logging

from dataclasses import dataclass

import httpx

from google import genai
from google.genai import types
from google.genai import errors

from config import (
    GOOGLE_API_KEY,
    GEMINI_MODEL,
    GEMINI_FALLBACK_MODEL,
    TEMPERATURE,
    MAX_OUTPUT_TOKENS,
    validate_config,
)


# ==================================================
# LOGGER
# ==================================================

logger = logging.getLogger(__name__)


# ==================================================
# RELIABILITY CONFIGURATION
# ==================================================

REQUEST_TIMEOUT_MS = 30_000

MAX_REQUEST_ATTEMPTS = 2

INITIAL_RETRY_DELAY = 1.0

MAX_RETRY_DELAY = 3.0

RETRY_STATUS_CODES = {
    408,
    429,
    500,
    502,
    503,
    504,
}

FALLBACK_STATUS_CODES = {
    404,
    *RETRY_STATUS_CODES,
}


# ==================================================
# CUSTOM EXCEPTION
# ==================================================

class LLMError(Exception):
    """Exception for LLM-related failures."""
    pass


# ==================================================
# RESPONSE MODEL
# ==================================================

@dataclass(frozen=True)
class LLMResponse:
    text: str
    model: str
    used_fallback: bool = False


# ==================================================
# GEMINI LLM ENGINE
# ==================================================

class GeminiLLM:

    def __init__(self):
        validate_config()

        self.primary_model = GEMINI_MODEL
        self.fallback_model = GEMINI_FALLBACK_MODEL

        self.client = genai.Client(
            api_key=GOOGLE_API_KEY,
            http_options=types.HttpOptions(
                timeout=REQUEST_TIMEOUT_MS,
                retry_options=types.HttpRetryOptions(
                    attempts=MAX_REQUEST_ATTEMPTS,
                    initial_delay=INITIAL_RETRY_DELAY,
                    max_delay=MAX_RETRY_DELAY,
                    exp_base=2.0,
                    jitter=0.0,
                    http_status_codes=sorted(
                        RETRY_STATUS_CODES
                    ),
                ),
            ),
        )

        logger.debug(
            "Gemini LLM initialized. "
            "Primary=%s, Fallback=%s, "
            "Timeout=%sms, Attempts=%s",
            self.primary_model,
            self.fallback_model,
            REQUEST_TIMEOUT_MS,
            MAX_REQUEST_ATTEMPTS,
        )


    # ==================================================
    # ERROR CLASSIFICATION
    # ==================================================

    @staticmethod
    def _get_status_code(
        error: Exception,
    ) -> int | None:

        status_code = getattr(error, "code", None)

        try:
            return int(status_code)

        except (TypeError, ValueError):
            return None


    @staticmethod
    def _is_network_error(
        error: Exception,
    ) -> bool:

        if isinstance(
            error,
            (
                TimeoutError,
                ConnectionError,
                httpx.TransportError,
            ),
        ):
            return True

        # Compatibility with SDK transport variants,
        # including HTTPX2-based exceptions.

        network_error_names = {
            "TimeoutException",
            "ConnectTimeout",
            "ReadTimeout",
            "WriteTimeout",
            "PoolTimeout",
            "ConnectError",
            "ReadError",
            "WriteError",
            "NetworkError",
            "RemoteProtocolError",
        }

        return any(
            cls.__name__ in network_error_names
            and cls.__module__.split(".")[0] in {
                "httpx",
                "httpx2",
                "httpcore",
                "httpcore2",
            }
            for cls in type(error).__mro__
        )


    def _should_use_fallback(
        self,
        error: Exception,
    ) -> bool:

        if self.primary_model == self.fallback_model:
            return False

        if not self.fallback_model:
            return False

        if isinstance(error, errors.APIError):

            status_code = self._get_status_code(
                error
            )

            return status_code in FALLBACK_STATUS_CODES

        return self._is_network_error(error)


    def _describe_error(
        self,
        error: Exception,
    ) -> str:

        status_code = self._get_status_code(error)

        if status_code is not None:
            return (
                f"{type(error).__name__} "
                f"(HTTP {status_code})"
            )

        return type(error).__name__


    # ==================================================
    # CONTENT GENERATION
    # ==================================================

    def _generate(
        self,
        model: str,
        prompt: str,
        system_instruction: str | None = None,
    ) -> str:

        response = self.client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=TEMPERATURE,
                max_output_tokens=MAX_OUTPUT_TOKENS,
            ),
        )

        text = response.text

        if not text or not text.strip():
            raise LLMError(
                "Model tidak menghasilkan respons teks."
            )

        return text.strip()


    # ==================================================
    # PRIMARY AND FALLBACK GENERATION
    # ==================================================

    def generate_response(
        self,
        prompt: str,
        system_instruction: str | None = None,
    ) -> LLMResponse:

        if not prompt or not prompt.strip():
            raise ValueError(
                "Prompt tidak boleh kosong."
            )

        try:

            text = self._generate(
                model=self.primary_model,
                prompt=prompt,
                system_instruction=system_instruction,
            )

            return LLMResponse(
                text=text,
                model=self.primary_model,
                used_fallback=False,
            )

        except LLMError:
            raise

        except Exception as primary_error:

            primary_description = self._describe_error(
                primary_error
            )

            logger.warning(
                "Primary model failed. "
                "Model=%s, Error=%s",
                self.primary_model,
                primary_description,
            )

            if not self._should_use_fallback(
                primary_error
            ):
                raise LLMError(
                    "Gemini API gagal menghasilkan respons. "
                    f"Jenis error: {primary_description}"
                ) from None

            logger.info(
                "Attempting fallback model: %s",
                self.fallback_model,
            )

            try:

                text = self._generate(
                    model=self.fallback_model,
                    prompt=prompt,
                    system_instruction=system_instruction,
                )

                logger.info(
                    "Fallback model succeeded: %s",
                    self.fallback_model,
                )

                return LLMResponse(
                    text=text,
                    model=self.fallback_model,
                    used_fallback=True,
                )

            except Exception as fallback_error:

                fallback_description = (
                    self._describe_error(
                        fallback_error
                    )
                )

                logger.error(
                    "Both Gemini models failed. "
                    "Primary=%s, PrimaryError=%s, "
                    "Fallback=%s, FallbackError=%s",
                    self.primary_model,
                    primary_description,
                    self.fallback_model,
                    fallback_description,
                )

                raise LLMError(
                    "Model utama dan model cadangan "
                    "tidak dapat menghasilkan respons. "
                    f"Primary: {primary_description}. "
                    f"Fallback: {fallback_description}."
                ) from None
