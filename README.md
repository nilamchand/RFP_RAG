# Nashville Airport Marriott RFP Query System

An AI-powered Retrieval Augmented Generation (RAG) system for querying historical RFP documents for the Nashville Airport Marriott. This system enables users to ask questions and get accurate answers based on 92+ RFP documents and training materials.

## Features

- **Semantic Search**: Vector-based search through all RFP documents using embeddings
- **Local AI**: Uses Ollama for private, cost-effective LLM inference
- **Source Citations**: Provides references to source documents for transparency
- **Web Interface**: User-friendly Streamlit interface
- **Document Types**: Supports both PDF and DOCX files
- **Metadata Filtering**: Filter by document type (request/response) and status (awarded/submitted)

## Architecture

- **Framework**: LlamaIndex for RAG orchestration
- **Vector Database**: Weaviate for storing document embeddings
- **LLM**: Ollama (local) - supports llama2, mistral, and other models
- **Embeddings**: HuggingFace sentence-transformers (all-MiniLM-L6-v2)
- **Interface**: Streamlit web application

## Prerequisites

- Python 3.9 or higher
- Docker (for Weaviate)
- Ollama (for local LLM)
- 8GB+ RAM recommended

## Installation

### 1. Clone or navigate to the project directory

```bash
cd /Users/nilamchandjain/Documents/rag/nashville
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up Weaviate (Vector Database)

Start Weaviate using Docker:

```bash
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
```

Verify Weaviate is running:
```bash
curl http://localhost:8080/v1/meta
```

### 5. Set up Ollama (Local LLM)

Install Ollama from [https://ollama.ai](https://ollama.ai)

Pull a model (recommended: llama2 or mistral):
```bash
ollama pull llama2
# or
ollama pull mistral
```

Verify Ollama is running:
```bash
ollama list
```

### 6. Configure environment

Copy the example environment file and edit if needed:
```bash
cp .env.example .env
```

Default configuration:
- Weaviate: `http://localhost:8080`
- Ollama: `http://localhost:11434`
- Model: `llama2`
- Embedding: `sentence-transformers/all-MiniLM-L6-v2`

## Usage

### Step 1: Index Documents

Before querying, you need to index all the documents into Weaviate:

```bash
python index_documents.py
```

This will:
1. Process all PDF and DOCX files in the current directory
2. Extract text and metadata
3. Create embeddings
4. Store in Weaviate vector database

**Note**: This process may take 10-20 minutes depending on your hardware and the number of documents.

### Step 2: Start the Web Interface

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Alternative: Command-line Testing

You can also test queries directly from the command line:

```bash
python query_engine.py
```

Or use it as a library:

```python
from query_engine import RFPQueryEngine

# Initialize
engine = RFPQueryEngine()

# Query
result = engine.query("What are the meeting room capacities?")
print(result['answer'])

# View sources
for source in result['sources']:
    print(f"Source: {source['metadata']['filename']}")
```

## File Structure

```
nashville/
├── README.md                      # This file
├── requirements.txt               # Python dependencies
├── .env.example                   # Example environment configuration
├── .gitignore                     # Git ignore rules
├── document_processor.py          # PDF/DOCX text extraction
├── index_documents.py             # Document indexing script
├── query_engine.py                # RAG query engine
├── app.py                         # Streamlit web interface
├── *.pdf                          # RFP PDF documents
└── *.docx                         # RFP DOCX documents
```

## Sample Questions

Here are some example questions you can ask:

- "What are the room rates for the Nashville Airport Marriott?"
- "What meeting facilities are available?"
- "What are the food and beverage options?"
- "What is the hotel's cancellation policy?"
- "What transportation services does the hotel provide?"
- "What are the check-in and check-out times?"
- "How many guest rooms does the hotel have?"
- "What are the AV capabilities in meeting rooms?"

## Document Metadata

The system automatically extracts metadata from filenames:

- **Document Type**: `request`, `response`, or `training`
- **Status**: `awarded`, `submitted`, or `reference`
- **File Type**: `pdf` or `docx`

You can filter by these metadata fields in the web interface.

## Troubleshooting

### Weaviate Connection Error

```bash
# Check if Weaviate is running
docker ps | grep weaviate

# Restart Weaviate
docker restart weaviate

# View Weaviate logs
docker logs weaviate
```

### Ollama Connection Error

```bash
# Check if Ollama is running
ollama list

# On macOS/Linux, Ollama runs as a service
# If not running, restart it from the Ollama app

# Test model
ollama run llama2 "Hello"
```

### Indexing Errors

If indexing fails:
1. Check that all PDF and DOCX files are readable
2. Ensure sufficient disk space
3. Verify Weaviate is running and accessible
4. Check Python dependencies are installed

### Memory Issues

If you encounter memory errors:
- Use a smaller embedding model
- Reduce chunk size in `index_documents.py`
- Process documents in batches
- Increase Docker memory allocation

## Performance Optimization

### Use a Faster Model

For faster responses, use a smaller Ollama model:
```bash
ollama pull mistral:7b-instruct
```

Update `.env`:
```
OLLAMA_MODEL=mistral:7b-instruct
```

### Use GPU Acceleration

If you have an NVIDIA GPU:
1. Install CUDA toolkit
2. Ollama will automatically use GPU
3. Significant speedup for inference

### Adjust Retrieval Parameters

In `query_engine.py`, adjust `similarity_top_k` to retrieve fewer documents:
```python
engine = RFPQueryEngine()
# Retrieves fewer documents = faster responses
```

## Advanced Usage

### Custom Embedding Models

To use a different embedding model, update `.env`:
```
EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2
```

Available models:
- `all-MiniLM-L6-v2` (default, fast, good quality)
- `all-mpnet-base-v2` (slower, better quality)
- `all-MiniLM-L12-v2` (medium speed/quality)

### Cloud Weaviate

To use Weaviate Cloud:
1. Sign up at [Weaviate Cloud](https://console.weaviate.cloud/)
2. Create a cluster
3. Update `.env`:
```
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-api-key
```

### Re-indexing

To re-index documents (e.g., after adding new files):
```bash
python index_documents.py
```

The script will delete the existing index and create a new one.

## API Usage

You can integrate the query engine into your own applications:

```python
from query_engine import RFPQueryEngine

# Initialize once
engine = RFPQueryEngine()

# Query multiple times
questions = [
    "What are the room rates?",
    "What meeting facilities are available?"
]

for question in questions:
    result = engine.query(question, include_sources=True)
    print(f"\nQ: {question}")
    print(f"A: {result['answer']}")

    if 'sources' in result:
        print(f"Sources: {len(result['sources'])}")
```

## Cost Considerations

This setup uses:
- **Ollama**: Free, runs locally
- **Weaviate**: Free (local Docker) or paid (cloud)
- **Embeddings**: Free (local HuggingFace models)

**Total cost**: $0 for local setup

Compare to cloud alternatives:
- OpenAI API: ~$0.03 per query
- Pinecone: $70+/month
- This solution: Free

## Security

- All processing happens locally
- No data sent to external APIs
- Documents remain on your machine
- Weaviate data stored in Docker volume

For production:
- Use authentication for Weaviate
- Add user authentication to Streamlit
- Use HTTPS
- Implement rate limiting

## Contributing

To extend this system:
1. Add new document types in `document_processor.py`
2. Customize prompts in `query_engine.py`
3. Add UI features in `app.py`
4. Implement custom retrievers for advanced filtering

## License

This project is for internal use at Nashville Airport Marriott.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review logs: `docker logs weaviate`
3. Test components individually
4. Check Ollama model availability

## Acknowledgments

Built with:
- [LlamaIndex](https://www.llamaindex.ai/)
- [Weaviate](https://weaviate.io/)
- [Ollama](https://ollama.ai/)
- [Streamlit](https://streamlit.io/)
- [HuggingFace](https://huggingface.co/)
