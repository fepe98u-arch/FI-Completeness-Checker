from __future__ import annotations

from typing import List

from .models import ComparisonResult, InstitutionMatch
from .normalizer import InstitutionNormalizer


class Comparator:
    """Compare company-submitted institutions with discovered institutions."""

    def __init__(self, normalizer: InstitutionNormalizer | None = None) -> None:
        self.normalizer = normalizer or InstitutionNormalizer()

    def compare(self, company_names: List[str], discovered_matches: List[InstitutionMatch]) -> List[ComparisonResult]:
        """Return comparison rows for each discovered institution occurrence."""
        normalized_company_names = {
            self._normalized_name(name)
            for name in company_names
            if self._normalized_name(name)
        }

        matched_company_names: set[str] = set()
        results: List[ComparisonResult] = []
        for match in discovered_matches:
            normalized_match_name = self._normalized_name(match.original_name)
            normalized_canonical_name = self._normalized_name(match.canonical_name)
            if normalized_match_name in normalized_company_names or normalized_canonical_name in normalized_company_names:
                comparison_result = "matching"
                if normalized_match_name in normalized_company_names:
                    matched_company_names.add(normalized_match_name)
                if normalized_canonical_name in normalized_company_names:
                    matched_company_names.add(normalized_canonical_name)
            elif self._is_manual_review_candidate(match):
                comparison_result = "manual_review"
            else:
                comparison_result = "additional_review"

            results.append(
                ComparisonResult(
                    standard_name=match.canonical_name,
                    original_name=match.original_name,
                    institution_type=match.institution_type,
                    comparison_result=comparison_result,
                    source_type=match.source_type,
                    source_file_name=match.source_file_name,
                    sheet_name=match.sheet_name,
                    row_number=match.row_number,
                    cell_address=match.location_text,
                    location_text=match.location_text,
                    evidence_text=match.evidence_text,
                    detection_method=match.detection_method,
                    confidence=match.confidence,
                    review_status=match.review_status,
                    audit_comment="",
                )
            )

        for company_name in company_names:
            normalized_company_name = self._normalized_name(company_name)
            if not normalized_company_name or normalized_company_name in matched_company_names:
                continue
            results.append(
                ComparisonResult(
                    standard_name=company_name,
                    original_name=company_name,
                    institution_type="unknown",
                    comparison_result="company_only",
                    source_type="company_list",
                    source_file_name="company_list",
                    sheet_name=None,
                    row_number=None,
                    cell_address=None,
                    location_text="",
                    evidence_text="",
                    detection_method="company_list",
                    confidence="medium",
                    review_status="confirmed",
                    audit_comment="",
                )
            )

        return results

    def _normalized_name(self, value: str) -> str:
        canonical_name, _, _ = self.normalizer.normalize(value)
        return canonical_name.strip().lower()

    def _is_manual_review_candidate(self, match: InstitutionMatch) -> bool:
        lowered = (match.original_name or "").lower()
        if lowered in {"국민", "우리", "하나", "신한", "농협", "수협"}:
            return True
        return False
