from pathlib import Path

from src.file_parser import FileParser
from src.institution_extractor import InstitutionExtractor
from src.models import ParsedDocument
from src.normalizer import InstitutionNormalizer


def test_extract_matches_from_excel_like_rows(tmp_path: Path) -> None:
    import pandas as pd

    file_path = tmp_path / "sample.xlsx"
    pd.DataFrame({"기관명": ["신한은행", "국민은행", "은행나무"]}).to_excel(file_path, index=False, engine="openpyxl")

    class FakeUpload:
        def __init__(self, path: Path) -> None:
            self.path = path

        def getvalue(self) -> bytes:
            return self.path.read_bytes()

    parser = FileParser()
    normalizer = InstitutionNormalizer(Path("data/financial_institution_aliases.csv"))
    extractor = InstitutionExtractor(normalizer)

    document = parser.parse_file(FakeUpload(file_path), file_path.name)
    matches = extractor.extract(document)

    assert len(matches) == 2
    assert {match.canonical_name for match in matches} == {"신한은행", "KB국민은행"}
