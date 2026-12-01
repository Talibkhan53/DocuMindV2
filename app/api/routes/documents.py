from fastapi import APIRouter, Depends, HTTPException, UploadFile
from app.api.routes.dependencies import get_service
from app.config import Settings, get_settings
from app.schema import ChatOut, ChatRequest, DocumentInfo, DocumentOut, SummaryOut
from app.Services.documind import DocuMindService

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentOut)
def upload_document(
    file: UploadFile,
    service: DocuMindService = Depends(get_service),
    settings: Settings = Depends(get_settings),
):
    data = file.file.read(settings.max_upload_bytes + 1)
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="File is too large")
    return service.add_document(file.filename or "upload", data)


@router.get("", response_model=list[DocumentInfo])
def list_documents(service: DocuMindService = Depends(get_service)):
    return service.list_documents()


@router.post("/{document_id}/chat", response_model=ChatOut)
def chat(document_id: str, body: ChatRequest, service: DocuMindService = Depends(get_service)):
    answer = service.ask(document_id=document_id,question=body.question)
    return answer


@router.post("/{document_id}/summarize", response_model=SummaryOut)
def summarize(document_id: str, service: DocuMindService = Depends(get_service)):
    summary = service.summarize(document_id=document_id)
    
    return summary

