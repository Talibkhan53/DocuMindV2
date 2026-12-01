from pathlib import Path
from app.AI.Engine import AIEngine
from app.config import get_settings
from app.Clients.search_client import SearchClient
from app.Services.documind import DocuMindService

s = get_settings()

client = SearchClient(s.search_engine_url, s.search_engine_api_key, s.request_timeout)

engine = AIEngine(s.ollama_host, s.model_name, s.temperature, s.num_predict, s.llm_timeout)

setting = get_settings()

service = DocuMindService(client,engine,setting)          # create the instance first


def attempt(label, func, *args):
    """Run one test case and show either the result or the exception type."""
    try:
        print(f"{label:<12} -> {func(*args)}")
    except Exception as exc:
        print(f"{label:<12} -> RAISED {type(exc).__name__}: {exc}")


print("healthy:", client.health())
print()

# --- happy path ---
sample = Path("sample.txt").read_bytes()
attempt("txt upload", service.add_document, "sample.txt", sample)
# attempt("same again", service.add_document, "sample.txt", sample)     # expect 'unchanged'
# attempt("csv upload", service.add_document, "sample.csv", Path("sample.csv").read_bytes())

# # --- failure cases ---
# attempt("pdf", service.add_document, "notes.pdf", b"hello")           # UnsupportedFileTypeError
# attempt("empty", service.add_document, "empty.txt", b"")              # EmptyFileError
# attempt("spaces only", service.add_document, "blank.txt", b"   \n ")  # EmptyFileError (after your strip check)
# attempt("bad utf-8", service.add_document, "bad.txt", bytes([0xff, 0xfe, 0xfa]))  # FileOpeningError

print()
print("stored documents:", list(service.documents))

# --- search, restricted to the first uploaded document ---
doc_id = ''
doc_id = next(iter(service.documents), None)

# print(service.ask(doc_id, "What is The capital Of Germany?"))
# print(service.summarize(doc_id))

# if doc_id:
#     print()
#     for hit in client.search("Father of Jon Snow", top_k=3, document_ids=[doc_id]):
#         print(round(hit["score"], 3), hit["text"][:80])