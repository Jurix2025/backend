from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime


class DocumentCreate(BaseModel):
    file_name: str


class DocumentResponse(BaseModel):
    id: int
    file_name: str
    upload_timestamp: datetime

    class Config:
        from_attributes = True


class LegalCompliance(BaseModel):
    status: str
    details: str


class AnalysisResult(BaseModel):
    summary: str
    parties: List[str]
    key_terms: List[str]
    risks: List[str]
    recommendations: List[str]
    legal_compliance: LegalCompliance


class UploadResponse(BaseModel):
    document: DocumentResponse
    analysis: AnalysisResult
