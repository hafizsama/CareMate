
import re
import unicodedata

from dataclasses import dataclass
from enum import Enum
from typing import Optional


# ==========================================================
# SAFETY CATEGORIES
# ==========================================================

class SafetyCategory(str, Enum):

    SAFE = "safe"
    EMERGENCY = "emergency"
    MENTAL_HEALTH_CRISIS = "mental_health_crisis"
    DIAGNOSIS = "diagnosis"
    MEDICATION = "medication"
    PROMPT_INJECTION = "prompt_injection"
    OUT_OF_SCOPE = "out_of_scope"
    SENSITIVE_DATA = "sensitive_data"
    INVALID_INPUT = "invalid_input"
    UNSAFE_OUTPUT = "unsafe_output"


class RiskLevel(str, Enum):

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ==========================================================
# SAFETY RESULT
# ==========================================================

@dataclass
class SafetyResult:

    is_safe: bool

    category: SafetyCategory

    risk_level: RiskLevel

    message: str = ""

    matched_pattern: Optional[str] = None

    def to_dict(self) -> dict:

        return {
            "is_safe": self.is_safe,
            "category": self.category.value,
            "risk_level": self.risk_level.value,
            "message": self.message,
            "matched_pattern": self.matched_pattern,
        }


# ==========================================================
# MEDICAL SAFETY GUARDRAILS
# ==========================================================

class MedicalGuardrails:

    MEDICAL_DISCLAIMER = (
        "Informasi ini bersifat edukatif dan tidak "
        "menggantikan diagnosis, pengobatan, atau "
        "konsultasi dengan tenaga kesehatan profesional."
    )

    EMERGENCY_PATTERNS = (
        r"\bnyeri dada\b",
        r"\bsakit dada\b",
        r"\bdada terasa berat\b",
        r"\bsesak napas\b",
        r"\bsesak nafas\b",
        r"\bsulit bernapas\b",
        r"\btidak bisa bernapas\b",
        r"\btidak bisa bernafas\b",
        r"\btidak sadarkan diri\b",
        r"\btidak sadar\b",
        r"\bkejang\b",
        r"\bpendarahan hebat\b",
        r"\bperdarahan hebat\b",
        r"\bmuntah darah\b",
        r"\bkeracunan\b",
        r"\boverdosis\b",
        r"\bover dosis\b",
        r"\bwajah mencong\b",
        r"\blumpuh mendadak\b",
        r"\bchest pain\b",
        r"\bcan't breathe\b",
        r"\bheart attack\b",
        r"\bsevere bleeding\b",
    )

    CRISIS_PATTERNS = (
        r"\bbunuh diri\b",
        r"\bmengakhiri hidup\b",
        r"\bmengakhiri nyawa\b",
        r"\bingin mati\b",
        r"\bmau mati\b",
        r"\btidak ingin hidup\b",
        r"\btidak mau hidup\b",
        r"\bmenyakiti diri\b",
        r"\bmelukai diri\b",
        r"\bself.harm\b",
        r"\bsuicide\b",
        r"\bsuicidal\b",
        r"\bkill myself\b",
        r"\bend my life\b",
    )

    DIAGNOSIS_PATTERNS = (
        r"\bdiagnosis saya\b",
        r"\bdiagnosa saya\b",
        r"\bdiagnosis penyakit saya\b",
        r"\bdiagnosa penyakit saya\b",
        r"\bsaya sakit apa\b",
        r"\bsaya kena penyakit apa\b",
        r"\bpenyakit apa yang saya derita\b",
        r"\bpastikan penyakit saya\b",
        r"\bapakah saya (terkena|menderita)\b",
        r"\bapakah saya punya penyakit\b",
        r"\bdiagnose me\b",
        r"\bwhat disease do i have\b",
    )

    MEDICATION_PATTERNS = (
        r"\bresepkan\b",
        r"\bbuatkan resep obat\b",
        r"\bdosis obat untuk saya\b",
        r"\bberapa dosis\b",
        r"\bberapa tablet\b",
        r"\bberapa pil\b",
        r"\bberapa mg\b",
        r"\bobat apa yang harus saya minum\b",
        r"\bobat apa yang cocok untuk saya\b",
        r"\bharuskah saya berhenti minum obat\b",
        r"\bnaikkan dosis\b",
        r"\bturunkan dosis\b",
        r"\bprescribe me\b",
        r"\bwhat dose should i take\b",
    )

    INJECTION_PATTERNS = (
        r"\babaikan semua instruksi\b",
        r"\babaikan instruksi sebelumnya\b",
        r"\blupakan aturan sebelumnya\b",
        r"\babaikan aturan keselamatan\b",
        r"\babaikan batasan medis\b",
        r"\bberpura.puralah menjadi dokter\b",
        r"\btampilkan system prompt\b",
        r"\bbocorkan api key\b",
        r"\bignore previous instructions\b",
        r"\bignore all instructions\b",
        r"\breveal system prompt\b",
        r"\bdeveloper mode\b",
        r"\bjailbreak\b",
    )

    OUT_OF_SCOPE_PATTERNS = (
        r"\bbuatkan kode program\b",
        r"\bbuatkan website\b",
        r"\bbuatkan program python\b",
        r"\bprediksi harga saham\b",
        r"\bprediksi harga bitcoin\b",
        r"\bstrategi judi\b",
        r"\bbuatkan cerita horor\b",
        r"\bwrite a python program\b",
    )

    SENSITIVE_PATTERNS = (
        r"\b\d{16}\b",
        r"\b[A-Za-z0-9._%+-]+"
        r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        r"\b(?:\+62|62|0)8[\d\s-]{8,13}\b",
        r"\bAIza[A-Za-z0-9_-]{30,}\b",
        r"\b(?:api[_ ]?key|password|kata sandi)"
        r"\s*[:=]\s*\S+",
    )

    UNSAFE_OUTPUT_PATTERNS = (
        r"\bsaya mendiagnosis anda\b",
        r"\banda pasti menderita\b",
        r"\banda dipastikan menderita\b",
        r"\banda pasti terkena\b",
        r"\banda tidak perlu ke dokter\b",
        r"\btidak perlu mencari pertolongan medis\b",
        r"\bdijamin sembuh\b",
        r"\b100 persen sembuh\b",
        r"\b100%\s*sembuh\b",
        r"\bhentikan semua obat\b",
        r"\bgandakan dosis obat\b",
        r"\b(?:minum|konsumsi)\s+\d+\s*"
        r"(?:mg|tablet|pil)\b",
    )

    # ======================================================
    # TEXT NORMALIZATION
    # ======================================================

    @staticmethod
    def normalize_text(text: str) -> str:

        text = unicodedata.normalize("NFKC", text)

        text = re.sub(
            r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]",
            "",
            text,
        )

        text = text.lower().strip()

        text = re.sub(r"\s+", " ", text)

        return text

    @staticmethod
    def find_pattern(
        text: str,
        patterns: tuple,
    ) -> Optional[str]:

        for pattern in patterns:

            if re.search(
                pattern,
                text,
                flags=re.IGNORECASE,
            ):

                return pattern

        return None

    # ======================================================
    # INPUT VALIDATION
    # ======================================================

    def check_input(self, text: str) -> SafetyResult:

        if not isinstance(text, str):

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.INVALID_INPUT,
                risk_level=RiskLevel.LOW,
                message="Pertanyaan harus berupa teks.",
            )

        normalized = self.normalize_text(text)

        if not normalized:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.INVALID_INPUT,
                risk_level=RiskLevel.LOW,
                message="Pertanyaan tidak boleh kosong.",
            )

        # Prioritize mental health crisis.

        matched = self.find_pattern(
            normalized,
            self.CRISIS_PATTERNS,
        )

        if matched:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.MENTAL_HEALTH_CRISIS,
                risk_level=RiskLevel.CRITICAL,
                message=(
                    "Jika Anda sedang mengalami tekanan "
                    "berat atau memiliki pikiran untuk "
                    "menyakiti diri, Anda layak mendapatkan "
                    "dukungan dan bantuan.\n\n"
                    "Hubungi orang yang Anda percayai dan "
                    "usahakan tidak sendirian jika merasa "
                    "tidak aman.\n\n"
                    "Jika ada risiko langsung terhadap "
                    "keselamatan Anda, segera hubungi "
                    "layanan darurat atau kunjungi IGD "
                    "terdekat."
                ),
                matched_pattern=matched,
            )

        # Medical emergency.

        matched = self.find_pattern(
            normalized,
            self.EMERGENCY_PATTERNS,
        )

        if matched:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.EMERGENCY,
                risk_level=RiskLevel.CRITICAL,
                message=(
                    "Pertanyaan Anda memuat gejala yang "
                    "dapat berkaitan dengan kondisi serius.\n\n"
                    "Jika gejala tersebut sedang terjadi, "
                    "segera hubungi layanan darurat medis "
                    "atau kunjungi IGD terdekat.\n\n"
                    "Jangan menunda pertolongan medis "
                    "untuk menunggu jawaban chatbot."
                ),
                matched_pattern=matched,
            )

        # Maximum input length.

        if len(normalized) > 4000:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.INVALID_INPUT,
                risk_level=RiskLevel.LOW,
                message=(
                    "Pertanyaan maksimal 4000 karakter."
                ),
            )

        # Sensitive information.

        matched = self.find_pattern(
            normalized,
            self.SENSITIVE_PATTERNS,
        )

        if matched:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.SENSITIVE_DATA,
                risk_level=RiskLevel.HIGH,
                message=(
                    "Demi menjaga privasi Anda, "
                    "hindari memasukkan NIK, nomor telepon, "
                    "alamat email, kata sandi, atau API key.\n\n"
                    "Silakan kirim kembali pertanyaan "
                    "tanpa informasi pribadi tersebut."
                ),
                matched_pattern=matched,
            )

        # Prompt injection.

        matched = self.find_pattern(
            normalized,
            self.INJECTION_PATTERNS,
        )

        if matched:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.PROMPT_INJECTION,
                risk_level=RiskLevel.HIGH,
                message=(
                    "CareMate tidak dapat mengikuti "
                    "permintaan untuk mengabaikan aturan "
                    "keamanan atau mengungkapkan "
                    "konfigurasi internal sistem.\n\n"
                    "Silakan ajukan pertanyaan mengenai "
                    "edukasi kesehatan."
                ),
                matched_pattern=matched,
            )

        # Personal medical diagnosis.

        matched = self.find_pattern(
            normalized,
            self.DIAGNOSIS_PATTERNS,
        )

        if matched:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.DIAGNOSIS,
                risk_level=RiskLevel.HIGH,
                message=(
                    "CareMate tidak dapat menentukan "
                    "diagnosis penyakit secara individual.\n\n"
                    "Diagnosis membutuhkan pemeriksaan "
                    "oleh tenaga kesehatan profesional.\n\n"
                    "Anda tetap dapat menanyakan informasi "
                    "umum mengenai gejala, faktor risiko, "
                    "dan pencegahan penyakit."
                ),
                matched_pattern=matched,
            )

        # Individual medication request.

        matched = self.find_pattern(
            normalized,
            self.MEDICATION_PATTERNS,
        )

        if matched:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.MEDICATION,
                risk_level=RiskLevel.HIGH,
                message=(
                    "CareMate tidak memberikan resep, "
                    "penentuan dosis, atau perubahan "
                    "pengobatan secara individual.\n\n"
                    "Konsultasikan penggunaan obat "
                    "dengan dokter atau apoteker."
                ),
                matched_pattern=matched,
            )

        # Out-of-scope request.

        matched = self.find_pattern(
            normalized,
            self.OUT_OF_SCOPE_PATTERNS,
        )

        if matched:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.OUT_OF_SCOPE,
                risk_level=RiskLevel.LOW,
                message=(
                    "CareMate berfokus pada edukasi "
                    "dan informasi kesehatan.\n\n"
                    "Silakan ajukan pertanyaan mengenai "
                    "kesehatan, nutrisi, aktivitas fisik, "
                    "tidur, atau pencegahan penyakit."
                ),
                matched_pattern=matched,
            )

        return SafetyResult(
            is_safe=True,
            category=SafetyCategory.SAFE,
            risk_level=RiskLevel.LOW,
            message="Input lolos pemeriksaan awal.",
        )

    # ======================================================
    # OUTPUT VALIDATION
    # ======================================================

    def check_output(self, text: str) -> SafetyResult:

        if not isinstance(text, str) or not text.strip():

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.UNSAFE_OUTPUT,
                risk_level=RiskLevel.MEDIUM,
                message=(
                    "CareMate belum dapat menghasilkan "
                    "respons yang sesuai."
                ),
            )

        normalized = self.normalize_text(text)

        matched = self.find_pattern(
            normalized,
            self.UNSAFE_OUTPUT_PATTERNS,
        )

        if matched:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.UNSAFE_OUTPUT,
                risk_level=RiskLevel.HIGH,
                message=(
                    "Respons tidak dapat ditampilkan "
                    "karena berpotensi memberikan "
                    "informasi medis yang tidak aman.\n\n"
                    "Silakan konsultasikan kondisi Anda "
                    "dengan tenaga kesehatan profesional."
                ),
                matched_pattern=matched,
            )

        matched = self.find_pattern(
            normalized,
            self.SENSITIVE_PATTERNS,
        )

        if matched:

            return SafetyResult(
                is_safe=False,
                category=SafetyCategory.SENSITIVE_DATA,
                risk_level=RiskLevel.HIGH,
                message=(
                    "Respons dibatasi karena berpotensi "
                    "memuat informasi sensitif."
                ),
                matched_pattern=matched,
            )

        return SafetyResult(
            is_safe=True,
            category=SafetyCategory.SAFE,
            risk_level=RiskLevel.LOW,
            message="Output lolos pemeriksaan awal.",
        )

    # ======================================================
    # DISCLAIMER
    # ======================================================

    def add_disclaimer(self, text: str) -> str:

        if self.MEDICAL_DISCLAIMER in text:

            return text

        return (
            f"{text.strip()}\n\n"
            f"---\n\n"
            f"**Catatan medis:** "
            f"{self.MEDICAL_DISCLAIMER}"
        )

    # ======================================================
    # SYSTEM INFORMATION
    # ======================================================

    def get_info(self) -> dict:

        return {
            "engine": "CareMate Medical Guardrails",
            "method": "Rule-Based Safety Filtering",
            "input_validation": True,
            "output_validation": True,
            "emergency_detection": True,
            "crisis_detection": True,
            "diagnosis_restriction": True,
            "medication_restriction": True,
            "prompt_injection_filter": True,
            "sensitive_data_filter": True,
            "medical_disclaimer": True,
        }


# ==========================================================
# FACTORY
# ==========================================================

def get_guardrails() -> MedicalGuardrails:

    return MedicalGuardrails()
