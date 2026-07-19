from pathlib import Path

from src.normalizer import InstitutionNormalizer


def test_normalize_known_alias() -> None:
    normalizer = InstitutionNormalizer(Path("data/financial_institution_aliases.csv"))
    canonical_name, institution_type, accepted = normalizer.normalize("KB 국민")
    assert canonical_name == "KB국민은행"
    assert institution_type == "bank"
    assert accepted is True


def test_reject_ambiguous_general_term_without_context() -> None:
    normalizer = InstitutionNormalizer(Path("data/financial_institution_aliases.csv"))
    canonical_name, institution_type, accepted = normalizer.normalize("국민")
    assert canonical_name == ""
    assert institution_type == ""
    assert accepted is False
