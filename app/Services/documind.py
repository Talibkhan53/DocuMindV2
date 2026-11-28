import hashlib
import tempfile
from pathlib import Path
from app.Clients.search_client import SearchClient
from app.FileLoaders.main_loader import MainLoader
from exceptions import FileOpeningError,EmptyFileError

class DocuMindService:
    """Business logic: load files, index them, answer questions."""

    def __init__(self, search_client: SearchClient) -> None:
        
        self.search = search_client
        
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