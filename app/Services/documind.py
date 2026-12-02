import hashlib
import tempfile
from pathlib import Path
from app.Clients.search_client import SearchClient
from app.AI.Engine import AIEngine
from app.FileLoaders.main_loader import MainLoader
from app.exceptions import FileOpeningError,DocumentNotFoundError,EmptyFileError
from app.ContextBuilder.context_builder import ContextBuilder
from app.Prompt.prompt import PromptBuilder
from app.config import Settings

class DocuMindService:
    """Business logic: load files, index them, answer questions."""

    def __init__(self, search_client: SearchClient , ai_engine:AIEngine,settings:Settings  ) -> None:
        
        self.search = search_client
        self.ai_engine = ai_engine
        # document_id -> {"file_name": ..., "text": ..., "chunks": ...}
        self.documents: dict[str, dict] = {}

    def add_document(self, file_name: str, data: bytes) -> dict:
        
        file_name = Path(file_name).name            # drop any folder part
        
        suffix = Path(file_name).suffix.lower()

        with tempfile.TemporaryDirectory() as tmp:
            
            path = Path(tmp) / f"upload{suffix}"    
            
            path.write_bytes(data)

            loader = MainLoader.get_loader(path)                     
            
            loader.validate_file(path)       

            try:
                text = loader.read_file(path)

                if not text.strip():
                    raise EmptyFileError("File Contains No Text!")

            except UnicodeDecodeError:
                 raise FileOpeningError("File must be UTF-8 encoded text")
                

        document_id = hashlib.sha256(text.encode("utf-8")).hexdigest()[:32]             
        
        result = self.search.index_document(document_id,file_name,text)                            

        self.documents[document_id] = {"file_name":file_name,"text":text,"chunks":result["chunks"]}       

        return {"document_id": document_id, "file_name": file_name,
                "chunks": result["chunks"], "status": result["status"]}


    def ask(self, document_id: str , question: str) -> dict :    
        
            if document_id not in self.documents:
                raise DocumentNotFoundError("The Document Does Not Exist in DataBase,Try Indexing it First")
            
            hits = self.search.search(query=question , document_ids=[document_id])

            if not hits:
                 return{"answer": "I couldn't find this in the document.", "sources": []}

            context = ContextBuilder().build(hits)

            prompt = PromptBuilder().build_answer_prompt(question=question,context=context)

            answer = self.ai_engine.generate(prompt)
            
            sources = [{"file_name": h["file_name"], "chunk_index": h["chunk_index"],
                "score": h["score"]} for h in hits]
            
            return {"answer": answer, "sources": sources}

    def summarize(self,document_id:str) -> dict:
         if document_id not in self.documents:
            raise DocumentNotFoundError("The Document Does Not Exist in DataBase,Try Indexing it First")
                     
         text = self.documents[document_id]["text"]

         prompt = PromptBuilder().build_summary_prompt(text=text)

         answer = self.ai_engine.generate(prompt=prompt)

         return {"summary":answer}     


    def list_documents(self) -> list[dict] :
        return [
            {
                "document_id": document_id ,
                "file_name":document_data["file_name"],
                "chunks":document_data["chunks"]
            }
            for document_id , document_data in self.documents.items()
        ]
         