# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Retrieval Augmented Generation (RAG) system for querying Nashville Airport Marriott RFP documents. The system uses:
- **Weaviate** as the vector database
- **Ollama** for local LLM inference
- **HuggingFace SentenceTransformers** for embeddings
- **Streamlit** for the web interface

The system processes 92+ PDF and DOCX files containing RFP requests, responses, and training materials.

## Development Setup

### Prerequisites
- Python 3.9+ with venv
- Docker (for Weaviate)
- Ollama installed locally

### Initial Setup
```bash
# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start Weaviate
docker run -d \
  -p 8080:8080 \
  -p 50051:50051 \
  --name weaviate \
  -e QUERY_DEFAULTS_LIMIT=25 \
  -e AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED=true \
  -e PERSISTENCE_DATA_PATH='/var/lib/weaviate' \
  -e DEFAULT_VECTORIZER_MODULE='none' \
  -e CLUSTER_HOSTNAME='node1' \
  semitechnologies/weaviate:latest

# Configure environment
cp .env.example .env
```

### Common Commands

**Index documents (required before first use):**
```bash
python index_documents.py
```

**Run the web interface:**
```bash
streamlit run app.py
```

**Test queries via CLI:**
```bash
python query_engine.py
```

**Verify Weaviate is running:**
```bash
curl http://localhost:8080/v1/meta
```

**Check Ollama models:**
```bash
ollama list
```

**Restart Weaviate:**
```bash
docker restart weaviate
```

## Architecture

### Core Components

**document_processor.py** - Document extraction layer
- Handles PDF (PyMuPDF) and DOCX (python-docx) text extraction
- Parses filename metadata to extract document_type (request/response/training) and status (awarded/submitted/reference)
- Returns structured document data with metadata

**index_documents.py** - Indexing pipeline
- Creates/recreates Weaviate schema (deletes existing class)
- Chunks documents into 512-word segments with 50-word overlap
- Generates embeddings via SentenceTransformer
- Batch uploads to Weaviate with embeddings and metadata
- Processes documents sequentially with progress tracking

**query_engine.py** - Query orchestration (RFPQueryEngine class)
- Embeds query using same SentenceTransformer model
- Performs vector similarity search in Weaviate
- Constructs context from top-k retrieved chunks
- Calls Ollama API with structured prompt containing context
- Returns answer with source document citations

**app.py** - Streamlit UI
- Caches RFPQueryEngine initialization via @st.cache_resource
- Provides query interface with optional metadata filters
- Displays answers with expandable source citations including relevance scores

### Key Design Patterns

**Vector Search Flow:**
1. User query → SentenceTransformer embedding
2. Weaviate nearVector search returns top-k chunks with distance scores
3. Chunks concatenated into context with document labels
4. Context + query sent to Ollama with prompt template
5. Response returned with source metadata

**Document Metadata Extraction:**
- Filename patterns: `*_request_*`, `*_response_*`, `*_awarded_*`, `*_submitted_*`
- Defaults: document_type="training", status="reference" for non-matching files

**Environment Configuration:**
- All service URLs and model names configurable via .env
- Defaults: Weaviate (localhost:8080), Ollama (localhost:11434), llama2 model

## Code Modification Guidelines

### Adding New Document Types

Update `document_processor.py` line 66-78 to add new metadata extraction patterns:
```python
if "newtype" in filename:
    metadata["document_type"] = "newtype"
```

### Changing Chunk Size

Modify `index_documents.py` line 102 `chunk_text()` parameters:
- `chunk_size`: words per chunk (default: 512)
- `overlap`: overlapping words between chunks (default: 50)

**Important:** Re-index all documents after changing chunk parameters.

### Customizing Prompts

Edit `query_engine.py` line 83-90 to modify the prompt template sent to Ollama. The current prompt instructs the LLM to answer only from context.

### Adding Metadata Filters

Weaviate filtering requires modifying `query_engine.py` line 67-73 to add `.with_where()` clauses. Current `query_with_filters()` implementation (line 181-202) only adds filter hints to the prompt.

### Changing Embedding Model

1. Update EMBEDDING_MODEL in .env
2. Re-run `index_documents.py` to regenerate embeddings
3. Ensure same model used in both indexing and query_engine

**Compatible models:** Any sentence-transformers model from HuggingFace

### Switching LLM Models

Update OLLAMA_MODEL in .env. Ensure model is pulled locally:
```bash
ollama pull <model-name>
```

No re-indexing needed when changing LLM models.

## Troubleshooting

**Weaviate connection errors:** Check `docker ps | grep weaviate` and verify port 8080 is accessible

**Ollama timeouts:** Increase timeout in `query_engine.py` line 100 (default: 120s)

**Memory issues during indexing:** Reduce batch_size in `index_documents.py` line 118 (default: 10)

**Empty search results:** Verify documents were indexed successfully and Weaviate class "NashvilleRFP" exists

## Testing Approach

The system includes minimal automated tests. Test manually via:
- `query_engine.py` main function (line 205-237) runs a test query
- `document_processor.py` main function (line 102-114) tests document processing
- Use Streamlit interface for end-to-end testing

When modifying core components, test the full pipeline: document processing → indexing → query → response generation.
