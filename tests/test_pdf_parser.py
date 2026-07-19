from pathlib import Path

from src.file_parser import FileParser


def _build_simple_pdf(text: str) -> bytes:
    content = f"BT /F1 12 Tf 100 100 Td ({text}) Tj ET".encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 144] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(content)} >>\nstream\n".encode("latin-1") + content + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]

    pdf_parts = []
    offsets = [0]
    for obj in objects:
        pdf_parts.append(f"{len(pdf_parts) + 1} 0 obj\n".encode("latin-1"))
        offsets.append(len(b"".join(pdf_parts)))
        pdf_parts.append(obj + b"\nendobj\n")

    pdf_body = b"".join(pdf_parts)
    xref_offset = len(b"%PDF-1.4\n") + len(pdf_body)
    xref_entries = [b"0000000000 65535 f \n"]
    for offset in offsets[1:]:
        xref_entries.append(f"{offset:010d} 00000 n \n".encode("latin-1"))
    xref = b"xref\n0 6\n" + b"".join(xref_entries)
    trailer = b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n" + str(xref_offset).encode("latin-1") + b"\n%%EOF"
    return b"%PDF-1.4\n" + pdf_body + xref + trailer


def test_parse_pdf_file(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.pdf"
    file_path.write_bytes(_build_simple_pdf("Shinhan"))

    class FakeUpload:
        def __init__(self, path: Path) -> None:
            self.path = path

        def getvalue(self) -> bytes:
            return self.path.read_bytes()

    parser = FileParser()
    document = parser.parse_file(FakeUpload(file_path), file_path.name)

    assert document.source_type == "pdf"
    assert any("Shinhan" in cell.get("value", "") for cell in document.cells)
