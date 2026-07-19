from __future__ import annotations

import csv
import os
import re
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

from .models import ParsedDocument


class FileParser:
    """Parse Excel, CSV, and PDF files into normalized document content."""

    def parse_file(self, uploaded_file: Any, file_name: str) -> ParsedDocument:
        """Parse a supported file and return a normalized document representation."""
        suffix = Path(file_name).suffix.lower()

        if suffix in {".xlsx", ".xls"}:
            return self._parse_excel(uploaded_file, file_name)
        if suffix == ".csv":
            return self._parse_csv(uploaded_file, file_name)
        if suffix == ".pdf":
            return self._parse_pdf(uploaded_file, file_name)
        raise ValueError(f"Unsupported file type: {file_name}")

    def _parse_excel(self, uploaded_file: Any, file_name: str) -> ParsedDocument:
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file_name).suffix) as temp_file:
            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name

        try:
            excel_file = pd.ExcelFile(temp_path)
            rows: list[dict[str, Any]] = []
            cells: list[dict[str, Any]] = []
            text_blocks: list[str] = []
            for sheet_name in excel_file.sheet_names:
                sheet_df = pd.read_excel(temp_path, sheet_name=sheet_name)
                for row_idx, row in sheet_df.iterrows():
                    row_dict = {str(col): ("" if pd.isna(value) else str(value)) for col, value in row.items()}
                    rows.append({"sheet_name": sheet_name, "row_number": row_idx + 2, **row_dict})
                    for col_name, value in row_dict.items():
                        cells.append({"sheet_name": sheet_name, "row_number": row_idx + 2, "column_name": col_name, "value": value})
                        if value:
                            text_blocks.append(str(value))
            return ParsedDocument(source_type="excel", source_file_name=file_name, rows=rows, cells=cells, text_blocks=text_blocks)
        finally:
            try:
                os.unlink(temp_path)
            except PermissionError:
                pass

    def _parse_csv(self, uploaded_file: Any, file_name: str) -> ParsedDocument:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as temp_file:
            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name

        try:
            with open(temp_path, "r", encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                rows = []
                cells = []
                text_blocks = []
                for row_idx, row in enumerate(reader, start=2):
                    row_dict = {key: ("" if value is None else str(value)) for key, value in row.items()}
                    rows.append({"row_number": row_idx, **row_dict})
                    for col_name, value in row_dict.items():
                        cells.append({"row_number": row_idx, "column_name": col_name, "value": value})
                        if value:
                            text_blocks.append(str(value))
            return ParsedDocument(source_type="csv", source_file_name=file_name, rows=rows, cells=cells, text_blocks=text_blocks)
        finally:
            try:
                os.unlink(temp_path)
            except PermissionError:
                pass

    def _parse_pdf(self, uploaded_file: Any, file_name: str) -> ParsedDocument:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name

        try:
            text = self._extract_pdf_text(temp_path)
            text_blocks = [text] if text else []
            cells = [{"row_number": 1, "column_name": "content", "value": text}] if text else []
            return ParsedDocument(source_type="pdf", source_file_name=file_name, rows=[{"row_number": 1, "content": text}], cells=cells, text_blocks=text_blocks)
        finally:
            try:
                os.unlink(temp_path)
            except PermissionError:
                pass

    def _extract_pdf_text(self, temp_path: str) -> str:
        try:
            import pypdf
        except ImportError:
            return ""

        try:
            reader = pypdf.PdfReader(temp_path)
            texts = []
            for page in reader.pages:
                content = page.extract_text() or ""
                if content:
                    texts.append(content)
            return "\n".join(texts)
        except Exception:
            return ""
