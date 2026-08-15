import pytest
from pathlib import Path
from app.analyzer.document_analyzer import DocumentAnalyzer
from app.models.export import ExportOptions
from app.exporters.pdf import PDFExporter
from app.exporters.docx import DOCXExporter
from app.exporters.xlsx import XLSXExporter
from app.exporters.csv import CSVExporter
from app.exporters.json import JSONExporter
from app.exporters.markdown import MarkdownExporter


@pytest.fixture
def sample_doc():
    html = """
    <html>
      <head><title>Test Page</title></head>
      <body>
        <h1>Test Syllabus</h1>
        <p>Some paragraph text for syllabus.</p>
        <table>
          <thead><tr><th>Subject</th><th>Score</th></tr></thead>
          <tbody><tr><td>Math</td><td>95</td></tr></tbody>
        </table>
      </body>
    </html>
    """
    return DocumentAnalyzer.analyze(html, {"url": "http://example.com"})


def test_pdf_exporter(sample_doc, tmp_path):
    out_pdf = tmp_path / "test.pdf"
    exporter = PDFExporter()
    res = exporter.export(sample_doc, [], ExportOptions(), out_pdf)
    assert res.exists()
    assert res.stat().st_size > 0


def test_docx_exporter(sample_doc, tmp_path):
    out_docx = tmp_path / "test.docx"
    exporter = DOCXExporter()
    res = exporter.export(sample_doc, [], ExportOptions(), out_docx)
    assert res.exists()
    assert res.stat().st_size > 0


def test_xlsx_exporter(sample_doc, tmp_path):
    out_xlsx = tmp_path / "test.xlsx"
    exporter = XLSXExporter()
    res = exporter.export(sample_doc, [], ExportOptions(), out_xlsx)
    assert res.exists()
    assert res.stat().st_size > 0


def test_markdown_exporter(sample_doc, tmp_path):
    out_md = tmp_path / "test.md"
    exporter = MarkdownExporter()
    res = exporter.export(sample_doc, [], ExportOptions(), out_md)
    assert res.exists()
    content = out_md.read_text(encoding="utf-8")
    assert "# Test Syllabus" in content
    assert "Math" in content
