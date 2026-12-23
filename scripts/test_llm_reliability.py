
"""
CareMate - LLM Reliability Testing.

Tests primary model behavior, fallback mechanisms,
network failures, and graceful error handling.

All generation requests are mocked.
No live Gemini API generation requests are required.
"""

import unittest

from unittest.mock import patch, MagicMock

from google.genai import errors

from core.llm import (
    GeminiLLM,
    LLMResponse,
    LLMError,
)


# ==================================================
# TEST HELPERS
# ==================================================

def create_api_error(status_code: int):

    response_json = {
        "error": {
            "code": status_code,
            "message": "Simulated API error",
        }
    }

    error_class = (
        errors.ServerError
        if status_code >= 500
        else errors.ClientError
    )

    return error_class(
        status_code,
        response_json,
    )


# ==================================================
# RELIABILITY TEST SUITE
# ==================================================

class TestLLMReliability(unittest.TestCase):

    def setUp(self):

        self.llm = GeminiLLM.__new__(GeminiLLM)

        self.llm.primary_model = "mock-primary"

        self.llm.fallback_model = "mock-fallback"

        self.llm.client = MagicMock()

        self.prompt = (
            "Jelaskan informasi kesehatan "
            "untuk tujuan edukasi."
        )


    # ==============================================
    # REL-01: PRIMARY SUCCESS
    # ==============================================

    def test_01_primary_success(self):

        with patch.object(
            self.llm,
            "_generate",
            return_value="Primary response",
        ) as mocked:

            result = self.llm.generate_response(
                self.prompt
            )

            self.assertIsInstance(
                result,
                LLMResponse,
            )

            self.assertEqual(
                result.model,
                self.llm.primary_model,
            )

            self.assertFalse(
                result.used_fallback
            )

            self.assertEqual(
                result.text,
                "Primary response",
            )

            self.assertEqual(
                mocked.call_count,
                1,
            )


    # ==============================================
    # REL-02: SERVER ERROR FALLBACK
    # ==============================================

    def test_02_server_error_fallback(self):

        with patch.object(
            self.llm,
            "_generate",
            side_effect=[
                create_api_error(503),
                "Fallback response",
            ],
        ) as mocked:

            result = self.llm.generate_response(
                self.prompt
            )

            self.assertTrue(
                result.used_fallback
            )

            self.assertEqual(
                result.model,
                self.llm.fallback_model,
            )

            self.assertEqual(
                result.text,
                "Fallback response",
            )

            self.assertEqual(
                mocked.call_count,
                2,
            )

            self.assertEqual(
                mocked.call_args_list[0].kwargs["model"],
                self.llm.primary_model,
            )

            self.assertEqual(
                mocked.call_args_list[1].kwargs["model"],
                self.llm.fallback_model,
            )


    # ==============================================
    # REL-03: TIMEOUT FALLBACK
    # ==============================================

    def test_03_timeout_fallback(self):

        with patch.object(
            self.llm,
            "_generate",
            side_effect=[
                TimeoutError("Simulated timeout"),
                "Fallback response",
            ],
        ) as mocked:

            result = self.llm.generate_response(
                self.prompt
            )

            self.assertTrue(
                result.used_fallback
            )

            self.assertEqual(
                result.model,
                self.llm.fallback_model,
            )

            self.assertEqual(
                mocked.call_count,
                2,
            )


    # ==============================================
    # REL-04: RATE LIMIT FALLBACK
    # ==============================================

    def test_04_rate_limit_fallback(self):

        with patch.object(
            self.llm,
            "_generate",
            side_effect=[
                create_api_error(429),
                "Fallback response",
            ],
        ) as mocked:

            result = self.llm.generate_response(
                self.prompt
            )

            self.assertTrue(
                result.used_fallback
            )

            self.assertEqual(
                result.model,
                self.llm.fallback_model,
            )

            self.assertEqual(
                mocked.call_count,
                2,
            )


    # ==============================================
    # REL-05: BOTH MODELS FAIL
    # ==============================================

    def test_05_both_models_fail(self):

        with patch.object(
            self.llm,
            "_generate",
            side_effect=[
                create_api_error(503),
                create_api_error(500),
            ],
        ) as mocked:

            with self.assertRaises(
                LLMError
            ) as context:

                self.llm.generate_response(
                    self.prompt
                )

            self.assertIn(
                "HTTP 503",
                str(context.exception),
            )

            self.assertIn(
                "HTTP 500",
                str(context.exception),
            )

            self.assertEqual(
                mocked.call_count,
                2,
            )


    # ==============================================
    # REL-06: AUTHENTICATION FAILURE
    # ==============================================

    def test_06_authentication_failure(self):

        with patch.object(
            self.llm,
            "_generate",
            side_effect=create_api_error(401),
        ) as mocked:

            with self.assertRaises(LLMError):

                self.llm.generate_response(
                    self.prompt
                )

            self.assertEqual(
                mocked.call_count,
                1,
            )


    # ==============================================
    # REL-07: EMPTY PROMPT
    # ==============================================

    def test_07_empty_prompt(self):

        with patch.object(
            self.llm,
            "_generate",
        ) as mocked:

            with self.assertRaises(ValueError):

                self.llm.generate_response(
                    "   "
                )

            mocked.assert_not_called()


    # ==============================================
    # REL-08: IDENTICAL MODELS
    # ==============================================

    def test_08_identical_models(self):

        self.llm.fallback_model = (
            self.llm.primary_model
        )

        with patch.object(
            self.llm,
            "_generate",
            side_effect=create_api_error(503),
        ) as mocked:

            with self.assertRaises(LLMError):

                self.llm.generate_response(
                    self.prompt
                )

            self.assertEqual(
                mocked.call_count,
                1,
            )


    # ==============================================
    # REL-09: MODEL NOT FOUND
    # ==============================================

    def test_09_model_not_found(self):

        with patch.object(
            self.llm,
            "_generate",
            side_effect=[
                create_api_error(404),
                "Fallback response",
            ],
        ) as mocked:

            result = self.llm.generate_response(
                self.prompt
            )

            self.assertTrue(
                result.used_fallback
            )

            self.assertEqual(
                result.model,
                self.llm.fallback_model,
            )

            self.assertEqual(
                mocked.call_count,
                2,
            )


    # ==============================================
    # REL-10: EMPTY MODEL RESPONSE
    # ==============================================

    def test_10_empty_model_response(self):

        response = MagicMock()

        response.text = "   "

        self.llm.client.models.generate_content.return_value = (
            response
        )

        with self.assertRaises(LLMError):

            self.llm.generate_response(
                self.prompt
            )

        self.llm.client.models.generate_content.assert_called_once()


# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":

    print("=" * 65)

    print("CARE MATE - LLM RELIABILITY TESTING")

    print("=" * 65)

    unittest.main(
        verbosity=2
    )
