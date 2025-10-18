from fastapi import APIRouter, UploadFile, File, Header, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import io

from ..database import get_db
from ..models import Document
from ..schemas import UploadResponse, DocumentResponse
from ..services.openai_service import OpenAIService
from ..utils.file_reader import extract_text_from_file

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    x_language: Optional[str] = Header(None, alias="X-Language"),
    db: Session = Depends(get_db)
):
    if not x_language:
        raise HTTPException(
            status_code=400,
            detail="X-Language header is required"
        )

    allowed_extensions = ["pdf", "docx", "txt"]
    file_extension = file.filename.lower().split(".")[-1]
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
        )

    try:
        file_content = await file.read()
        file_io = io.BytesIO(file_content)

        document_text = extract_text_from_file(file_io, file.filename)

        if not document_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Document appears to be empty or could not be read"
            )

        db_document = Document(file_name=file.filename)
        db.add(db_document)
        db.commit()
        db.refresh(db_document)

        print("DOCUMENT ID", db_document.id)

        openai_service = OpenAIService()
        analysis_result = openai_service.analyze_document(
            document_text=document_text,
            language=x_language
        )

        return UploadResponse(
            document=DocumentResponse(
                id=db_document.id,
                file_name=db_document.file_name,
                upload_timestamp=db_document.upload_timestamp
            ),
            analysis=analysis_result
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Document analysis failed: {str(e)}"
        )
