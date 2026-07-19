from __future__ import annotations

import re
from typing import List, Tuple

from .models import InstitutionMatch, ParsedDocument
from .normalizer import InstitutionNormalizer


class InstitutionExtractor:
    """Extract and normalize likely financial institution names from parsed document content."""

    def __init__(self, normalizer: InstitutionNormalizer | None = None) -> None:
        self.normalizer = normalizer or InstitutionNormalizer()

    def extract(self, document: ParsedDocument) -> List[InstitutionMatch]:
        """Extract matches by scanning cells and text blocks."""
        matches: List[InstitutionMatch] = []
        for cell in document.cells:
            value = str(cell.get("value") or "").strip()
            if not value:
                continue
            if self._is_probably_not_institution(value):
                continue
            canonical_name, institution_type, accepted = self.normalizer.normalize(value, context=self._build_context(document, cell))
            if not accepted:
                continue
            if canonical_name:
                matches.append(
                    InstitutionMatch(
                        canonical_name=canonical_name,
                        original_name=value,
                        institution_type=institution_type,
                        source_type=document.source_type,
                        source_file_name=document.source_file_name,
                        sheet_name=cell.get("sheet_name"),
                        row_number=cell.get("row_number"),
                        location_text=self._build_location(cell),
                        evidence_text=value,
                        detection_method="alias_match",
                        confidence="high",
                        review_status="confirmed",
                        source_index=cell.get("row_number"),
                    )
                )
        return self._deduplicate(matches)

    def _build_context(self, document: ParsedDocument, cell: dict) -> str:
        context_parts = [str(cell.get("value") or "")]
        context_parts.extend([str(block) for block in document.text_blocks[:5]])
        return " | ".join(context_parts)

    def _build_location(self, cell: dict) -> str:
        sheet_name = cell.get("sheet_name")
        row_number = cell.get("row_number")
        if sheet_name:
            return f"Sheet:{sheet_name}, Row:{row_number}"
        if row_number is not None:
            return f"Row:{row_number}"
        return "Unknown"

    def _is_probably_not_institution(self, value: str) -> bool:
        lowered = value.lower().strip()
        if not lowered:
            return True
        if re.search(r"\b(은행나무|계좌 담당자|금융기관 일반|주거래은행)\b", lowered):
            return True
        if re.fullmatch(r"[가-힣]{1,2}", lowered):
            return True
        return False

    def _deduplicate(self, matches: List[InstitutionMatch]) -> List[InstitutionMatch]:
        seen: set[Tuple[str, str, str, str, int | None]] = set()
        deduped: List[InstitutionMatch] = []
        for match in matches:
            key = (match.canonical_name, match.original_name, match.source_file_name, match.location_text, match.row_number)
            if key in seen:
                continue
            seen.add(key)
            deduped.append(match)
        return deduped
