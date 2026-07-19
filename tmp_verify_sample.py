from pathlib import Path
import pandas as pd
from src.file_parser import FileParser
from src.institution_extractor import InstitutionExtractor
from src.normalizer import InstitutionNormalizer
from src.comparator import Comparator

company_path = Path('sample_data/company_institution_list.csv')
comparison_path = Path('sample_data/comparison_data.csv')

company_df = pd.read_csv(company_path)
company_names = [str(v) for v in company_df.iloc[:, 0].dropna().tolist()]

parser = FileParser()
normalizer = InstitutionNormalizer()
extractor = InstitutionExtractor(normalizer)
comparator = Comparator(normalizer)

class Upload:
    def __init__(self, path: Path):
        self.path = path
    def getvalue(self):
        return self.path.read_bytes()

parsed = parser.parse_file(Upload(comparison_path), comparison_path.name)
parsed.source_type = 'excel'
matches = extractor.extract(parsed)
results = comparator.compare(company_names, matches)
print('company_names', company_names)
print('matches', [(m.canonical_name, m.original_name) for m in matches])
print('results', [(r.standard_name, r.comparison_result) for r in results])
