from app.Services.documind import DocuMindService
from fastapi import Request,status,HTTPException

def get_service(request:Request) -> DocuMindService:
    service  = getattr(request.app.state, "service", None)

    if service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service is not ready",
        )
    return service