from pypdf import PdfReader
from docx import Document
from pathlib import Path

def load_document(file_path: str) -> str:
    try:
        extension = Path(file_path).suffix.lower()
        match extension:
            case ".txt":
                with open(file_path,"r",encoding="utf-8") as file:
                    contents = file.read()
                if not contents.strip():
                    raise ValueError("File contains no extractable texts")
                
            case ".pdf":
                with PdfReader(file_path) as reader:
                    contents = "\n".join(page.extract_text() or "" for page in reader.pages)
                if not contents.strip():
                    raise ValueError("PDF contains no extractable texts")
                
            case ".docx":  
                doc = Document(file_path)
                contents = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
                if not contents.strip():
                    raise ValueError("Document contains no extractable texts")
                                

            case _:
                raise ValueError(f"Unsupported file format: '{extension}'")
            
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Document not found: {file_path}") from exc
    
    return contents