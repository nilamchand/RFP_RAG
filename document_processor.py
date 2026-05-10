"""
Document processor for extracting text from PDF and DOCX files.
"""
import os
from pathlib import Path
from typing import List, Dict
import fitz  # PyMuPDF
from docx import Document
from tqdm import tqdm


class DocumentProcessor:
    """Process PDF and DOCX files to extract text content."""

    def __init__(self, documents_path: str = "."):
        self.documents_path = Path(documents_path)

    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """Extract text from a PDF file."""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text.strip()
        except Exception as e:
            print(f"Error processing PDF {pdf_path}: {e}")
            return ""

    def extract_text_from_docx(self, docx_path: Path) -> str:
        """Extract text from a DOCX file."""
        try:
            doc = Document(docx_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text.strip()
        except Exception as e:
            print(f"Error processing DOCX {docx_path}: {e}")
            return ""

    def process_document(self, file_path: Path) -> Dict[str, str]:
        """Process a single document and return metadata."""
        file_ext = file_path.suffix.lower()

        if file_ext == '.pdf':
            text = self.extract_text_from_pdf(file_path)
        elif file_ext == '.docx':
            text = self.extract_text_from_docx(file_path)
        else:
            print(f"Unsupported file type: {file_ext}")
            return None

        if not text:
            return None

        # Parse metadata from filename
        filename = file_path.stem
        metadata = {
            "filename": file_path.name,
            "file_path": str(file_path),
            "text": text,
            "file_type": file_ext[1:]  # Remove the dot
        }

        # Extract RFP-specific metadata from filename
        if "request" in filename:
            metadata["document_type"] = "request"
        elif "response" in filename:
            metadata["document_type"] = "response"
        else:
            metadata["document_type"] = "training"

        if "awarded" in filename:
            metadata["status"] = "awarded"
        elif "submitted" in filename:
            metadata["status"] = "submitted"
        else:
            metadata["status"] = "reference"

        return metadata

    def process_all_documents(self) -> List[Dict[str, str]]:
        """Process all PDF and DOCX files in the directory."""
        documents = []

        # Find all PDF and DOCX files
        pdf_files = list(self.documents_path.glob("*.pdf"))
        docx_files = list(self.documents_path.glob("*.docx"))
        all_files = pdf_files + docx_files

        print(f"Found {len(pdf_files)} PDF files and {len(docx_files)} DOCX files")

        for file_path in tqdm(all_files, desc="Processing documents"):
            doc_data = self.process_document(file_path)
            if doc_data:
                documents.append(doc_data)

        print(f"Successfully processed {len(documents)} documents")
        return documents


if __name__ == "__main__":
    # Test the processor
    processor = DocumentProcessor(".")
    docs = processor.process_all_documents()

    # Print sample
    if docs:
        print("\n=== Sample Document ===")
        print(f"Filename: {docs[0]['filename']}")
        print(f"Type: {docs[0]['document_type']}")
        print(f"Status: {docs[0]['status']}")
        print(f"Text length: {len(docs[0]['text'])} characters")
        print(f"First 500 chars:\n{docs[0]['text'][:500]}")
