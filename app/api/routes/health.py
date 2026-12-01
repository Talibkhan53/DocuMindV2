from fastapi import APIRouter, Depends
from app.api.routes.dependencies import get_service
from app.Services.documind import DocuMindService

router = APIRouter(tags=["health"])


@router.get("/health")
def health(service: DocuMindService = Depends(get_service)) -> dict:
    search_ok = service.search.health()
    return {
        "status": "ok" if search_ok else "degraded",
        "search_engine": search_ok,
    }