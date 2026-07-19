from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Dict, List, Tuple


class InstitutionNormalizer:
    """Normalize financial institution names using aliases from a CSV file."""

    def __init__(self, aliases_path: str | Path | None = None) -> None:
        self.aliases_path = Path(aliases_path or Path(__file__).resolve().parents[1] / "data" / "financial_institution_aliases.csv")
        self.alias_map: Dict[str, Tuple[str, str]] = {}
        self._load_aliases()

    def _load_aliases(self) -> None:
        with self.aliases_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                canonical_name = (row.get("canonical_name") or "").strip()
                alias = (row.get("alias") or "").strip()
                institution_type = (row.get("institution_type") or "bank").strip()
                if not canonical_name or not alias:
                    continue
                normalized_alias = self._normalize_text(alias)
                self.alias_map[normalized_alias] = (canonical_name, institution_type)

    def _normalize_text(self, value: str) -> str:
        if not value:
            return ""
        text = value.strip().lower()
        text = text.replace("㈜", "")
        text = re.sub(r"[\s\-_/()\[\]{}.,]+", "", text)
        text = re.sub(r"[^가-힣a-z0-9]+", "", text)
        return text

    def normalize(self, value: str, context: str | None = None) -> Tuple[str, str, bool]:
        """Normalize an institution name to a canonical name and return whether it is accepted.

        The function rejects ambiguous terms when the context does not suggest a financial institution.
        """
        if not value:
            return "", "", False

        cleaned_value = value.strip()
        normalized_value = self._normalize_text(cleaned_value)
        if not normalized_value:
            return "", "", False

        if normalized_value in self.alias_map:
            canonical_name, institution_type = self.alias_map[normalized_value]
            return canonical_name, institution_type, True

        if self._looks_like_ambiguous_general_term(cleaned_value, context):
            return "", "", False

        # Fallback: if there is a close alias match, use it.
        best_match = self._find_best_alias(normalized_value)
        if best_match is not None:
            canonical_name, institution_type = best_match
            return canonical_name, institution_type, True

        return cleaned_value, "unknown", False

    def _find_best_alias(self, normalized_value: str) -> Tuple[str, str] | None:
        best_match: Tuple[str, str] | None = None
        best_score = 0
        for alias, match in self.alias_map.items():
            if alias == normalized_value:
                return match
            score = self._score_similarity(normalized_value, alias)
            if score > best_score and score >= 0.8:
                best_score = score
                best_match = match
        return best_match

    def _score_similarity(self, left: str, right: str) -> float:
        if left == right:
            return 1.0
        if not left or not right:
            return 0.0
        if left in right or right in left:
            return 0.8
        return 0.0

    def _looks_like_ambiguous_general_term(self, value: str, context: str | None) -> bool:
        lowered = value.lower().strip()
        if lowered in {"국민", "우리", "하나", "신한", "농협", "수협", "기업", "산업", "씨티"}:
            if context is None:
                return True
            context_lower = context.lower()
            if not any(keyword in context_lower for keyword in ["은행", "계좌", "예금", "대출", "차입", "담보", "질권", "인감", "금융기관", "증권", "보험", "카드", "신탁", "지급보증", "약정"]):
                return True
        return False

    def get_aliases(self) -> List[Tuple[str, str, str]]:
        return [(canonical, alias, institution_type) for (canonical, alias, institution_type) in self.alias_map.values()]
