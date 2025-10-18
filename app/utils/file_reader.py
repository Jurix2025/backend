import io
from typing import BinaryIO
from PyPDF2 import PdfReader
from docx import Document
import zipfile


def read_pdf(file: BinaryIO) -> str:
    """Extract text from PDF file."""
    try:
        pdf_reader = PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        raise ValueError(f"Failed to read PDF file: {str(e)}")


def read_docx(file: BinaryIO) -> str:
    """Extract text from DOCX file."""
    try:
        file.seek(0)

        if not zipfile.is_zipfile(file):
            file.seek(0)
            content = file.read()
            try:
                text = content.decode('utf-8').strip()

                if text.startswith('<Error>') or '<Code>NoSuchKey</Code>' in text:
                    raise ValueError("The file appears to be a cloud storage error message, not an actual document. The original document may have been deleted or moved. Please download the actual document file and try again.")

                if len(text) < 10:
                    raise ValueError("The file appears to be empty or corrupted. Please ensure you have uploaded a valid document.")

                return text
            except UnicodeDecodeError:
                try:
                    return content.decode('latin-1').strip()
                except:
                    raise ValueError("File is not a valid DOCX format and cannot be read as text. Please ensure the file is a valid .docx file.")

        file.seek(0)
        doc = Document(file)
        text = ""

        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"

        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + " "
                text += "\n"

        return text.strip()
    except ValueError as ve:
        raise ve
    except Exception as e:
        raise ValueError(f"Failed to read DOCX file: {str(e)}")


def read_txt(file: BinaryIO) -> str:
    """Extract text from TXT file."""
    try:
        content = file.read()
        return content.decode("utf-8").strip()
    except Exception as e:
        raise ValueError(f"Failed to read TXT file: {str(e)}")


def extract_text_from_file(file: BinaryIO, filename: str) -> str:
    """
    Extract text from uploaded file based on its extension.

    Args:
        file: File object
        filename: Name of the file

    Returns:
        Extracted text content

    Raises:
        ValueError: If file type is not supported
    """
    file_extension = filename.lower().split(".")[-1]

    if file_extension == "pdf":
        return read_pdf(file)
    elif file_extension == "docx":
        return read_docx(file)
    elif file_extension == "txt":
        return read_txt(file)
    else:
        raise ValueError(f"Unsupported file type: {file_extension}. Supported types: pdf, docx, txt")
