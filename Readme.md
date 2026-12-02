# DocuMindV2 — Document Intelligence & RAG Application

A modular document intelligence application built with FastAPI, Streamlit, Sentence Transformers, and Ollama.

DocuMindV2 allows users to upload TXT and CSV documents, index their content, ask questions, and generate summaries using a locally hosted Large Language Model (LLM).

It uses a separate Semantic Search Engine service for document indexing and retrieval, keeping the retrieval infrastructure independent from the document intelligence application.

## Overview

DocuMindV2 implements a Retrieval-Augmented Generation (RAG) workflow.

Instead of sending an entire document to an LLM for every question, the application retrieves relevant text chunks from the indexed document and provides them as context to the language model.

The LLM generates its response using the retrieved context.

## Features

- **Document Upload:** Upload TXT and CSV files through a Streamlit interface.
- **Modular File Loading:** Factory-based loader selection based on file extension.
- **Text Processing:** Convert uploaded documents into searchable text.
- **Semantic Indexing:** Send document content to the Semantic Search Engine.
- **RAG-based Question Answering:** Retrieve relevant chunks before generating answers.
- **Source References:** Display source filename, chunk index, and similarity score.
- **Document Summarization:** Generate five-point summaries using the local LLM.
- **Local LLM Integration:** Generate responses through Ollama.
- **REST API:** Expose document operations through FastAPI.
- **Request Validation:** Validate requests and responses using Pydantic.
- **Containerization:** Includes Dockerfiles and Docker Compose configuration.

## Architecture

DocuMindV2 separates document processing, retrieval, and LLM generation into different components.

```text
                    User
                     |
                     v
               Streamlit UI
                     |
                     v
                FastAPI
                     |
                     v
              Document Upload
                     |
                     v
                MainLoader
                     |
              +------+------+
              |             |
              v             v
          TXT Loader    CSV Loader
              |             |
              +------+------+
                     |
                     v
                Extracted Text
                     |
                     v
              Document Service
                     |
                     v
           Semantic Search API
                     |
                     v
              ChromaDB Storage
                     |
              User Question
                     |
                     v
             Semantic Retrieval
                     |
                     v
              Context Builder
                     |
                     v
              Prompt Builder
                     |
                     v
                 Ollama
                     |
                     v
                Response
```

## RAG Workflow

### 1. Document Ingestion

The user uploads a TXT or CSV document through the Streamlit interface.

`MainLoader` selects the appropriate loader based on the file extension.

### 2. Document Indexing

The extracted text is sent to the Semantic Search Engine through an HTTP client.

The document is identified using a SHA-256-based identifier derived from its text.

### 3. Semantic Retrieval

When a user asks a question:

1. The application sends the question to the search service.
2. The search service generates a query embedding.
3. Relevant document chunks are retrieved from ChromaDB.
4. Retrieved chunks are passed to the ContextBuilder.

### 4. Answer Generation

The PromptBuilder constructs a prompt containing the question and retrieved context.

Ollama generates the answer using the configured local LLM.

The response includes source information for the retrieved chunks.

### 5. Document Summarization

The application sends the document's extracted text to Ollama with a summarization prompt.

The model is instructed to generate five concise bullet points using the supplied content.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| API Framework | FastAPI |
| User Interface | Streamlit |
| HTTP Client | HTTPX |
| Data Validation | Pydantic |
| LLM Runtime | Ollama |
| Default LLM | phi3:mini |
| Retrieval Service | Semantic Search Engine |
| Vector Database | ChromaDB |
| Containerization | Docker |

## Project Structure

```text
DocuMindV2/
│
├── app/
│   ├── AI/
│   │   └── Engine.py
│   │
│   ├── Clients/
│   │   └── search_client.py
│   │
│   ├── ContextBuilder/
│   │   └── context_builder.py
│   │
│   ├── FileLoaders/
│   │   ├── base_loader.py
│   │   ├── loaders.py
│   │   └── main_loader.py
│   │
│   ├── Prompt/
│   │   └── prompt.py
│   │
│   ├── Services/
│   │   └── documind.py
│   │
│   ├── api/
│   │   └── routes/
│   │
│   ├── config.py
│   ├── schema.py
│   ├── exceptions.py
│   └── main.py
│
├── ui/
│   ├── streamlit_app.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── tests/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── Readme.md
```

## API Endpoints

The FastAPI application exposes the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check application and search-service health |
| POST | `/documents` | Upload and index a document |
| GET | `/documents` | List documents in the current application process |
| POST | `/documents/{document_id}/chat` | Ask a question about a document |
| POST | `/documents/{document_id}/summarize` | Generate a document summary |

Interactive API documentation:

`http://localhost:8001/docs`

## Requirements

- Python 3.12 recommended for the supplied Docker image.
- Ollama installed and running.
- A compatible Ollama model.
- Semantic Search Engine running.
- Dependencies listed in `requirements.txt`.

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/Talibkhan53/DocuMindV2.git

cd DocuMindV2
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Ollama

Install Ollama and download the default model:

```bash
ollama pull phi3:mini
```

Ensure Ollama is running.

### 5. Start Semantic Search Engine

Clone and configure the companion repository separately.

Start its API from the repository root:

```bash
uvicorn app.main:app --reload --port 8000
```

### 6. Configure DocuMind

Create a `.env` file in the DocuMindV2 root:

```env
SEARCH_ENGINE_URL=http://localhost:8000
SEARCH_ENGINE_API_KEY=
OLLAMA_HOST=http://localhost:11434
MODEL_NAME=phi3:mini
```

If the search service has an API key configured, provide the same value in `SEARCH_ENGINE_API_KEY`.

### 7. Start the DocuMind API

From the DocuMindV2 root:

```bash
uvicorn app.main:app --reload --port 8001
```

### 8. Start the Streamlit interface

Open another terminal:

```bash
cd ui

pip install -r requirements.txt

streamlit run streamlit_app.py
```

Open the application:

- Streamlit: http://localhost:8501
- DocuMind API: http://localhost:8001
- API documentation: http://localhost:8001/docs

## Configuration

DocuMind reads application settings from environment variables or `.env`.

| Setting | Default |
|---|---|
| SEARCH_ENGINE_URL | http://localhost:8000 |
| SEARCH_ENGINE_API_KEY | Empty |
| OLLAMA_HOST | http://localhost:11434 |
| MODEL_NAME | phi3:mini |
| TOP_K | 3 |
| REQUEST_TIMEOUT | 30 |
| MAX_UPLOAD_BYTES | 5000000 |

## Current Limitations

- Only TXT and CSV documents are supported.
- The original document text and document registry are stored in application memory.
- Document chat and summarization require the document to be present in the current application process.
- ChromaDB persistence belongs to the separate retrieval service.
- Chat history is maintained in Streamlit session state.
- The application currently uses a single configured Ollama model.
- The supplied Docker Compose configuration requires the companion search-service build context and Dockerfile to be available at the configured sibling path.

## Future Improvements

- Persistent document registry and original document storage.
- PDF document support.
- Conversation history persistence.
- Improved source references with page-level citations.
- Streaming LLM responses.
- Retrieval evaluation and benchmarking.
- Improved error handling and automated testing.
- More configurable chunking and retrieval strategies.

## Related Project

**Semantic Search Engine**

The independent retrieval service used by DocuMindV2:

https://github.com/Talibkhan53/Semantic_Search_Engine

## Author

**Mohd Abu Talib Khan**

GitHub: https://github.com/Talibkhan53

---

Built to explore practical RAG architectures, semantic retrieval, local LLM integration, and modular AI application development.