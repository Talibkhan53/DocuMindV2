from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)

class Source(BaseModel):
    file_name: str
    chunk_index: int
    score: float

class ChatOut(BaseModel):
    answer: str
    sources: list[Source]

class SummaryOut(BaseModel):
    summary: str

class DocumentInfo(BaseModel):
    document_id: str
    file_name: str
    chunks: int

class DocumentOut(DocumentInfo):
    status: str      # indexed / updated / unchanged