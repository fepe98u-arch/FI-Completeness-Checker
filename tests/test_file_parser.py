from __future__ import annotations

from pathlib import Path

from src.file_parser import FileParser


class FakeUpload:
    def __init__(self, data: bytes) -> None:
        self._data = data

    def getvalue(self) -> bytes:
        return self._data


def _build_simple_pdf(text: str) -> bytes:
    if any(ord(ch) > 127 for ch in text):
        raise ValueError("PDF helper only supports ASCII text for this test")

    content = f"BT /F1 24 Tf 72 72 Td ({text}) Tj ET"
    objects = []
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n")
    objects.append(b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 144] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n")
    objects.append(f"4 0 obj\n<< /Length {len(content.encode('ascii'))} >>\nstream\n{content}\nendstream\nendobj\n".encode("ascii"))
    objects.append(b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(b"xref\n0 6\n")
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii"))
    return bytes(pdf)


def test_parse_pdf_file_returns_text_blocks() -> None:
    parser = FileParser()
    pdf_bytes = _build_simple_pdf("KB Bank")
    document = parser.parse_file(FakeUpload(pdf_bytes), "sample.pdf")

    assert document.source_type == "pdf"
    assert any("KB Bank" in block for block in document.text_blocks)
    assert document.cells


def test_read_company_pdf_list_extracts_lines() -> None:
    pdf_bytes = _build_simple_pdf("KB Bank\nShinhan Bank\nKookmin Bank")

    class FakeUploadData:
        def __init__(self, data: bytes) -> None:
            self._data = data
            self.name = "company_list.pdf"

        def getvalue(self) -> bytes:
            return self._data

    import app

    company_names = app._read_company_list(FakeUploadData(pdf_bytes))

    assert "KB Bank" in company_names
    assert "Shinhan Bank" in company_names
    assert "Kookmin Bank" in company_names
