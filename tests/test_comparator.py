from pathlib import Path

from src.comparator import Comparator
from src.models import InstitutionMatch
from src.normalizer import InstitutionNormalizer


def test_compare_marks_missing_institutions() -> None:
    normalizer = InstitutionNormalizer(Path("data/financial_institution_aliases.csv"))
    comparator = Comparator(normalizer)

    matches = [
        InstitutionMatch(
            canonical_name="신한은행",
            original_name="신한은행",
            institution_type="bank",
            source_type="excel",
            source_file_name="sample.xlsx",
            sheet_name="Sheet1",
            row_number=2,
            location_text="Sheet:Sheet1, Row:2, Cell:A2",
            evidence_text="신한은행",
            detection_method="alias_match",
            confidence="high",
        )
    ]

    results = comparator.compare(["KB국민은행"], matches)
    assert len(results) == 2
    assert {item.comparison_result for item in results} == {"additional_review", "company_only"}
    assert any(item.standard_name == "KB국민은행" and item.comparison_result == "company_only" for item in results)


def test_compare_returns_company_only_results() -> None:
    normalizer = InstitutionNormalizer(Path("data/financial_institution_aliases.csv"))
    comparator = Comparator(normalizer)

    results = comparator.compare(["KB국민은행", "신한은행"], [])

    assert len(results) == 2
    assert {item.comparison_result for item in results} == {"company_only"}


def test_compare_returns_company_only_for_unmatched_company_items() -> None:
    normalizer = InstitutionNormalizer(Path("data/financial_institution_aliases.csv"))
    comparator = Comparator(normalizer)

    matches = [
        InstitutionMatch(
            canonical_name="신한은행",
            original_name="신한은행",
            institution_type="bank",
            source_type="excel",
            source_file_name="sample.xlsx",
            sheet_name="Sheet1",
            row_number=2,
            location_text="Sheet:Sheet1, Row:2, Cell:A2",
            evidence_text="신한은행",
            detection_method="alias_match",
            confidence="high",
        )
    ]

    results = comparator.compare(["KB국민은행", "신한은행"], matches)

    assert len(results) == 2
    assert {item.comparison_result for item in results} == {"matching", "company_only"}
    assert any(item.standard_name == "KB국민은행" and item.comparison_result == "company_only" for item in results)
