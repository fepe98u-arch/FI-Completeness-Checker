from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class InstitutionMatch:
    """A detected institution occurrence from a source document."""

    canonical_name: str
    original_name: str
    institution_type: str
    source_type: str
    source_file_name: str
    sheet_name: str | None = None
    row_number: int | None = None
    location_text: str = ""
    evidence_text: str = ""
    detection_method: str = ""
    confidence: str = "medium"
    review_status: str = "confirmed"
    audit_comment: str = ""
    source_index: int | None = None


@dataclass
class ComparisonResult:
    """Comparison result between company submitted institutions and found institutions."""

    standard_name: str
    original_name: str
    institution_type: str
    comparison_result: str
    source_type: str
    source_file_name: str
    sheet_name: str | None
    row_number: int | None
    cell_address: str | None = None
    location_text: str = ""
    evidence_text: str = ""
    detection_method: str = ""
    confidence: str = "medium"
    review_status: str = "confirmed"
    audit_comment: str = ""
    source_index: int | None = None


@dataclass
class ParsedDocument:
    """Normalized content extracted from an uploaded document."""

    source_type: str
    source_file_name: str
    sheet_name: str | None = None
    rows: list[dict[str, Any]] = field(default_factory=list)
    cells: list[dict[str, Any]] = field(default_factory=list)
    text_blocks: list[str] = field(default_factory=list)
