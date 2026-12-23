import re
from typing import List, Dict, Tuple


class TopicDetector:
    """Mendeteksi topik kesehatan berdasarkan pertanyaan."""

    TOPIC_KEYWORDS: Dict[str, Tuple[str, ...]] = {
        "diabetes": (
            "diabetes",
            "diabetes melitus",
            "diabetes mellitus",
            "gula darah",
            "kencing manis",
            "insulin",
        ),

        "hypertension": (
            "hipertensi",
            "hypertension",
            "tekanan darah",
            "darah tinggi",
        ),

        "sleep_health": (
            "tidur",
            "insomnia",
            "kurang tidur",
            "kualitas tidur",
            "gangguan tidur",
        ),

        "mental_health": (
            "kesehatan mental",
            "stres",
            "stress",
            "depresi",
            "kecemasan",
            "anxiety",
            "burnout",
        ),

        "healthy_diet": (
            "pola makan",
            "makanan sehat",
            "gizi",
            "nutrisi",
            "diet",
            "makanan bergizi",
        ),

        "physical_activity": (
            "olahraga",
            "aktivitas fisik",
            "latihan fisik",
            "exercise",
            "kebugaran",
        ),

        "common_illness": (
            "demam",
            "batuk",
            "pilek",
            "flu",
            "diare",
            "sakit kepala",
            "penyakit umum",
        ),

        "general_health": (
            "kesehatan umum",
            "gaya hidup sehat",
            "pola hidup sehat",
            "menjaga kesehatan",
        ),

        "medical_safety": (
            "pertolongan pertama",
            "kondisi darurat",
            "kedaruratan medis",
            "keselamatan medis",
        ),
    }

    TOPIC_LABELS: Dict[str, str] = {
        "diabetes": "Diabetes",
        "hypertension": "Hipertensi",
        "sleep_health": "Kesehatan Tidur",
        "mental_health": "Kesehatan Mental",
        "healthy_diet": "Pola Makan Sehat",
        "physical_activity": "Aktivitas Fisik",
        "common_illness": "Penyakit Umum",
        "general_health": "Kesehatan Umum",
        "medical_safety": "Keselamatan Medis",
    }

    @staticmethod
    def normalize(text: str) -> str:
        """Normalisasi teks sebelum pemeriksaan."""

        text = text.lower().strip()

        return " ".join(text.split())

    def detect_topics(self, text: str) -> List[str]:
        """Mengambil seluruh topik yang disebutkan."""

        if not isinstance(text, str):
            return []

        normalized = self.normalize(text)

        matches = []

        for topic, keywords in self.TOPIC_KEYWORDS.items():

            positions = []

            for keyword in keywords:

                pattern = (
                    r"(?<!\w)"
                    + re.escape(keyword)
                    + r"(?!\w)"
                )

                match = re.search(
                    pattern,
                    normalized,
                )

                if match:
                    positions.append(match.start())

            if positions:
                matches.append(
                    (min(positions), topic)
                )

        matches.sort(key=lambda item: item[0])

        return [
            topic
            for _, topic in matches
        ]

    def get_topic_label(self, topic: str) -> str:
        """Mengambil nama topik yang mudah dibaca."""

        return self.TOPIC_LABELS.get(
            topic,
            topic,
        )

    def has_explicit_topic(self, text: str) -> bool:
        """Memeriksa keberadaan topik eksplisit."""

        return bool(
            self.detect_topics(text)
        )


def get_topic_detector() -> TopicDetector:
    """Factory untuk Topic Detector."""

    return TopicDetector()