import pytest
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from rag.document_loader import load_document
from docx import Document



def test_valid_text_file_loading(tmp_path):
    file_path = tmp_path / "test_document.txt"
    file_path.write_text("Sample clinic document", encoding="utf-8")
       
    contents = load_document(file_path)

    assert contents == "Sample clinic document"

def test_load_missing_file_raises_file_not_found_error(tmp_path):
    file_path = tmp_path / "test_document.txt"
    with pytest.raises(FileNotFoundError,match = f"Document not found: {file_path}"):
        contents = load_document(file_path)

def test_empty_text_file_loading(tmp_path):
    file_path = tmp_path / "test_document.txt"
    file_path.write_text("", encoding="utf-8")
       
    with pytest.raises(ValueError,match = "File contains no extractable texts"):
           contents = load_document(file_path)

    file_path = tmp_path / "test_document2.txt"
    file_path.write_text("   \n   \t  ", encoding="utf-8")
        
    with pytest.raises(ValueError,match = "File contains no extractable texts"):
            contents = load_document(file_path)

def test_valid_pdf_file_loading(tmp_path):
    file_path = tmp_path / "test_document.pdf"
    c = canvas.Canvas(str(file_path), pagesize=A4)
    _, height = A4

    c.drawString(50, height - 50, "Blood test preparation guidelines")
    c.save()
       
    contents = load_document(file_path)

    assert "Blood test preparation guidelines" in contents

def test_valid_empty_pdf_file_loading(tmp_path):
    file_path = tmp_path / "test_document.pdf"
    c = canvas.Canvas(str(file_path), pagesize=A4)
    _, height = A4

    c.drawString(50, height - 50, "")
    c.save()
       
    with pytest.raises(ValueError,match = "PDF contains no extractable texts"):
        contents = load_document(file_path)

def test_valid_docx_file_loading(tmp_path):
    file_path = tmp_path / "test_document.docx"
    doc = Document()
    doc.add_paragraph("Blood test preparation guidelines")
    doc.save(file_path)
       
    contents = load_document(file_path)

    assert contents == "Blood test preparation guidelines"

def test_valid_empty_docx_file_loading(tmp_path):
    file_path = tmp_path / "test_document.docx"
    doc = Document()
    doc.add_paragraph("")
    doc.save(file_path)
       
    with pytest.raises(ValueError,match = "Document contains no extractable texts"):
        contents = load_document(file_path)

    file_path = tmp_path / "empty_document.docx"
    doc = Document()
    doc.add_paragraph("\n \t")
    doc.save(file_path)
        
    with pytest.raises(ValueError,match = "Document contains no extractable texts"):
        contents = load_document(file_path)