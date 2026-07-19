from __future__ import annotations

from pathlib import Path
from typing import List

import pandas as pd

from .models import ComparisonResult


class ReportGenerator:
    """Generate Excel reports from comparison results."""

    def create_excel(self, results: List[ComparisonResult], output_path: str | Path) -> str:
        """Create an Excel report from results and return the output path."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        df = pd.DataFrame(
            [
                {
                    "표준 금융기관명": result.standard_name,
                    "원문에 표시된 명칭": result.original_name,
                    "금융기관 유형": result.institution_type,
                    "비교 결과": result.comparison_result,
                    "자료 유형": result.source_type,
                    "파일명": result.source_file_name,
                    "시트명": result.sheet_name,
                    "행 번호": result.row_number,
                    "셀 주소": result.cell_address,
                    "발견 위치": result.location_text,
                    "셀 원문": result.evidence_text,
                    "탐지 방식": result.detection_method,
                    "신뢰도": result.confidence,
                    "검토 상태": result.review_status,
                    "감사인 검토 의견": result.audit_comment,
                }
                for result in results
            ]
        )
        df.to_excel(output_path, index=False, engine="openpyxl")
        return str(output_path)
