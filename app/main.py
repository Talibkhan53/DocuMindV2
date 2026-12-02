from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.AI.Engine import AIEngine
from app.api.routes.documents import router as documents_router
from app.api.routes.health import router as health_router
from app.Clients.search_client import SearchClient
from app.config import get_settings
from app.exceptions import (
    DocumentNotFoundError, EmptyFileError, FileOpeningError, LLMError,
    SearchEngineError, SearchEngineUnavailableError, UnsupportedFileTypeError,
)
from app.Services.documind import DocuMindService


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    client = SearchClient(settings.search_engine_url,settings.search_engine_api_key,settings.request_timeout)            # url, api key, timeout from settings
    ai = AIEngine(settings.ollama_host,settings.model_name)                    # use YOUR constructor's parameters
    app.state.service = DocuMindService(client, ai, settings)
    yield
    client.close()


app = FastAPI(title="DocuMind", description="Chat with your documents", version="2.0.0", lifespan=lifespan)

app.include_router(health_router)
app.include_router(documents_router)

ERROR_STATUS = {
    UnsupportedFileTypeError: 415,
    EmptyFileError: 400,
    FileOpeningError: 400,
    DocumentNotFoundError: 404,
    SearchEngineUnavailableError: 503,
    SearchEngineError: 502,
    LLMError: 503,
}


def make_handler(status_code: int):
    async def handler(request: Request, exc: Exception):
        return JSONResponse(status_code=status_code, content={"detail": str(exc)})
    return handler


for exc_type, status_code in ERROR_STATUS.items():
    app.add_exception_handler(exc_type, make_handler(status_code))