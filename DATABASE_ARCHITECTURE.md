# Database Architecture & Metadata Structure

## Overview

This document provides a visual representation of how data is structured and stored in the Nashville Airport Marriott RFP Query System.

## System Architecture Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                         DOCUMENT SOURCES                             │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  │ PDF/DOCX Files
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      DOCUMENT PROCESSOR                              │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  • Extract text from PDF (PyMuPDF)                           │  │
│  │  • Extract text from DOCX (python-docx)                      │  │
│  │  • Parse filename for metadata                               │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  │ Extracted Text + Metadata
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                           INDEXER                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  1. Chunk text (512 words, 50 word overlap)                  │  │
│  │  2. Generate embeddings (SentenceTransformer)                │  │
│  │  3. Create vector + metadata objects                         │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  │ Vectors + Metadata
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      WEAVIATE VECTOR DB                              │
│                                                                       │
│                    Class: "NashvilleRFP"                             │
│                                                                       │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Object 1: Chunk + Vector + Metadata                        │    │
│  │  Object 2: Chunk + Vector + Metadata                        │    │
│  │  Object 3: Chunk + Vector + Metadata                        │    │
│  │  ...                                                         │    │
│  │  Object N: Chunk + Vector + Metadata                        │    │
│  └────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
```

## Document to Chunks Transformation

```
┌────────────────────────────────────────────────────────────────┐
│  Nashville_Airport_Marriott_abc123_request_awarded.pdf         │
│  Size: 81 KB | Pages: 15                                       │
└────────────────────────────────────────────────────────────────┘
                          │
                          │ Text Extraction
                          ▼
┌────────────────────────────────────────────────────────────────┐
│  Full Document Text (e.g., 5000 words)                         │
│  "The Nashville Airport Marriott is pleased to respond..."     │
└────────────────────────────────────────────────────────────────┘
                          │
                          │ Chunking (512 words, 50 overlap)
                          ▼
        ┌─────────────────┴─────────────────┬──────────────┐
        │                                   │              │
        ▼                                   ▼              ▼
┌──────────────┐                   ┌──────────────┐   ┌──────────────┐
│   Chunk 1    │                   │   Chunk 2    │   │   Chunk N    │
│  Words 1-512 │                   │ Words 463-974│...│ Words X-5000 │
└──────────────┘                   └──────────────┘   └──────────────┘
        │                                   │              │
        │ SentenceTransformer               │              │
        ▼                                   ▼              ▼
┌──────────────┐                   ┌──────────────┐   ┌──────────────┐
│  Vector 1    │                   │  Vector 2    │   │  Vector N    │
│ [384 dims]   │                   │ [384 dims]   │   │ [384 dims]   │
└──────────────┘                   └──────────────┘   └──────────────┘
        │                                   │              │
        └───────────────┬───────────────────┴──────────────┘
                        │
                        ▼
        ┌───────────────────────────────────────┐
        │    Stored in Weaviate with same       │
        │    metadata copied to each chunk      │
        └───────────────────────────────────────┘
```

## Weaviate Schema Structure

```
Class: "NashvilleRFP"
├── Description: "Nashville Airport Marriott RFP documents"
├── Vectorizer: "none" (we provide vectors manually)
│
└── Properties:
    ├── text (dataType: text)
    │   └── Description: "Document text content"
    │   └── Contains: Chunk text (up to 512 words)
    │
    ├── filename (dataType: text)
    │   └── Description: "Original filename"
    │   └── Example: "Nashville_Airport_Marriott_abc123_request_awarded.pdf"
    │
    ├── document_type (dataType: text)
    │   └── Description: "Type: request, response, or training"
    │   └── Values: ["request", "response", "training"]
    │
    ├── status (dataType: text)
    │   └── Description: "Status: awarded, submitted, or reference"
    │   └── Values: ["awarded", "submitted", "reference"]
    │
    └── file_type (dataType: text)
        └── Description: "File type: pdf or docx"
        └── Values: ["pdf", "docx"]
```

## Object Storage Structure

Each object in Weaviate looks like this:

```json
{
  "id": "uuid-generated-by-weaviate",
  "class": "NashvilleRFP",
  "properties": {
    "text": "The Nashville Airport Marriott is strategically located...",
    "filename": "Nashville_Airport_Marriott_abc123_request_awarded.pdf",
    "document_type": "request",
    "status": "awarded",
    "file_type": "pdf"
  },
  "vector": [0.123, -0.456, 0.789, ..., 0.234]  // 384 dimensions
}
```

## Metadata Extraction Logic

```
Filename: Nashville_Airport_Marriott_abc123_request_awarded.pdf
                                              │       │
                                              │       └─────┐
                                              └────┐         │
                                                   ▼         ▼
                                           ┌─────────────────────────┐
                                           │  Metadata Extraction    │
                                           └─────────────────────────┘
                                                       │
                        ┌──────────────────────────────┼──────────────────────────────┐
                        │                              │                              │
                        ▼                              ▼                              ▼
              ┌──────────────────┐          ┌──────────────────┐          ┌──────────────────┐
              │  document_type   │          │     status       │          │    file_type     │
              └──────────────────┘          └──────────────────┘          └──────────────────┘
                        │                              │                              │
        ┌───────────────┼───────────────┐    ┌────────┼────────┐                    │
        ▼               ▼               ▼    ▼        ▼        ▼                    ▼
  "request"      "response"      "training"  "awarded" "submitted" "reference"   Extract
  (if contains   (if contains    (default)   (if       (if         (default)     from
   "request")     "response")               contains  contains                   extension
                                            "awarded") "submitted")              (.pdf/.docx)
```

## Example: Complete Data Flow

```
INPUT FILE:
┌─────────────────────────────────────────────────────────────┐
│ Nashville_Airport_Marriott_abc123_response_awarded.pdf     │
│                                                             │
│ Content: "Dear Selection Committee, We are pleased to      │
│ submit our response to the RFP. Our hotel features 400     │
│ guest rooms, 15,000 sq ft of meeting space..."             │
│ (continues for 5000 words)                                 │
└─────────────────────────────────────────────────────────────┘

AFTER PROCESSING:
┌─────────────────────────────────────────────────────────────┐
│ WEAVIATE DATABASE - Class: NashvilleRFP                    │
│                                                             │
│ Object 1:                                                   │
│ ├─ text: "Dear Selection Committee, We are pleased..."     │
│ │         (512 words from position 0-512)                  │
│ ├─ filename: "Nashville_Airport_Marriott_abc123..."        │
│ ├─ document_type: "response"                               │
│ ├─ status: "awarded"                                        │
│ ├─ file_type: "pdf"                                        │
│ └─ vector: [0.12, -0.34, 0.56, ..., 0.78] (384D)          │
│                                                             │
│ Object 2:                                                   │
│ ├─ text: "...meeting space. Our professional staff has..." │
│ │         (512 words from position 463-974)                │
│ ├─ filename: "Nashville_Airport_Marriott_abc123..."        │
│ ├─ document_type: "response"                               │
│ ├─ status: "awarded"                                        │
│ ├─ file_type: "pdf"                                        │
│ └─ vector: [0.23, -0.45, 0.67, ..., 0.89] (384D)          │
│                                                             │
│ ... (continues for all chunks)                             │
└─────────────────────────────────────────────────────────────┘
```

## Query Flow with Vector Search

```
USER QUERY: "What meeting facilities are available?"
                        │
                        ▼
              ┌────────────────────┐
              │ SentenceTransformer│
              │  Encode Query      │
              └────────────────────┘
                        │
                        ▼
              Query Vector: [0.34, -0.67, ...]
                        │
                        ▼
┌───────────────────────────────────────────────────────────┐
│            WEAVIATE VECTOR SEARCH                         │
│                                                           │
│  1. Compare query vector with all stored vectors         │
│  2. Calculate cosine similarity (distance)               │
│  3. Return top-k most similar chunks                     │
└───────────────────────────────────────────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────────────────┐
│              SEARCH RESULTS (Top 5)                       │
│                                                           │
│  Result 1: distance=0.12                                 │
│  ├─ text: "Our hotel features 15,000 sq ft of meeting..." │
│  ├─ filename: "...response_awarded.pdf"                  │
│  └─ metadata: {type: response, status: awarded}          │
│                                                           │
│  Result 2: distance=0.18                                 │
│  ├─ text: "Meeting rooms include Grand Ballroom..."      │
│  └─ ...                                                   │
│                                                           │
│  ... (Results 3-5)                                       │
└───────────────────────────────────────────────────────────┘
                        │
                        ▼
              ┌────────────────────┐
              │   Build Context    │
              │ (Concatenate texts)│
              └────────────────────┘
                        │
                        ▼
              ┌────────────────────┐
              │   Send to Ollama   │
              │   with Context     │
              └────────────────────┘
                        │
                        ▼
              ┌────────────────────┐
              │  Generated Answer  │
              │   + Source Refs    │
              └────────────────────┘
```

## Database Statistics Example

```
┌─────────────────────────────────────────────────────────────┐
│                  WEAVIATE DATABASE STATS                    │
├─────────────────────────────────────────────────────────────┤
│  Total Documents Processed: 92                              │
│  Total Chunks/Objects Stored: ~3,500-5,000                  │
│  Vector Dimensions: 384                                     │
│  Average Chunks per Document: ~40-55                        │
│                                                             │
│  Document Type Distribution:                                │
│  ├─ Request:   ~46 documents (50%)                         │
│  ├─ Response:  ~46 documents (50%)                         │
│  └─ Training:   ~1 document                                │
│                                                             │
│  Status Distribution:                                       │
│  ├─ Awarded:     ~20 documents (22%)                       │
│  ├─ Submitted:   ~71 documents (77%)                       │
│  └─ Reference:   ~1 document  (1%)                         │
│                                                             │
│  File Type Distribution:                                    │
│  ├─ PDF:   ~91 files (99%)                                 │
│  └─ DOCX:  ~1 file  (1%)                                   │
└─────────────────────────────────────────────────────────────┘
```

## Vector Embedding Details

```
Embedding Model: sentence-transformers/all-MiniLM-L6-v2
├─ Dimensions: 384
├─ Max Sequence Length: 256 tokens
├─ Model Size: ~80 MB
└─ Speed: ~2000 sentences/second on CPU

Vector Representation:
┌────────────────────────────────────────────────────────┐
│  Each chunk is converted to a 384-dimensional vector   │
│                                                        │
│  Example Vector (truncated):                          │
│  [                                                     │
│     0.0234,  -0.1234,   0.5678,  -0.2345,  0.8901,   │
│    -0.3456,   0.6789,  -0.1234,   0.4567, -0.7890,   │
│     ...                                               │
│    (384 values total)                                 │
│  ]                                                     │
│                                                        │
│  These vectors capture semantic meaning and enable    │
│  similarity search based on meaning, not just keywords│
└────────────────────────────────────────────────────────┘
```

## Storage Comparison: Before vs After Chunking

```
ORIGINAL DOCUMENT:
┌──────────────────────────────────────┐
│  File: example.pdf                   │
│  Size: 100 KB                        │
│  Pages: 20                           │
│  Words: 5,000                        │
│                                      │
│  Stored as: 1 document              │
└──────────────────────────────────────┘

AFTER CHUNKING IN WEAVIATE:
┌──────────────────────────────────────┐
│  Stored as: ~10 separate objects     │
│                                      │
│  Object 1: Words 1-512    + Vector  │
│  Object 2: Words 463-974  + Vector  │
│  Object 3: Words 925-1436 + Vector  │
│  ...                                │
│  Object 10: Words 4489-5000 + Vector│
│                                      │
│  Each object has full metadata       │
│  Total storage per doc: ~500 KB     │
│  (text + vectors + metadata)         │
└──────────────────────────────────────┘

WHY CHUNKING?
• Improves retrieval precision (find exact relevant sections)
• Fits within embedding model token limits (256 tokens)
• Better context for LLM (focused, relevant chunks)
• Enables overlap to preserve context boundaries
```

## Metadata Filtering (Query Time)

```
Currently Implemented: Prompt-based filtering
┌─────────────────────────────────────────────────────────┐
│  User Query: "What are meeting facilities?"             │
│  Filter: document_type="response", status="awarded"     │
│                                                         │
│  Enhanced Query Sent to Search:                        │
│  "What are meeting facilities? Focus on response       │
│   documents. Prioritize awarded documents."            │
└─────────────────────────────────────────────────────────┘

Potential Enhancement: Native Weaviate filtering
┌─────────────────────────────────────────────────────────┐
│  Use Weaviate .with_where() clause:                    │
│                                                         │
│  .with_where({                                         │
│    "operator": "And",                                  │
│    "operands": [                                       │
│      {                                                 │
│        "path": ["document_type"],                     │
│        "operator": "Equal",                           │
│        "valueText": "response"                        │
│      },                                               │
│      {                                                │
│        "path": ["status"],                           │
│        "operator": "Equal",                          │
│        "valueText": "awarded"                        │
│      }                                               │
│    ]                                                  │
│  })                                                    │
│                                                         │
│  This would filter at database level before vector     │
│  search, improving performance and accuracy.           │
└─────────────────────────────────────────────────────────┘
```

## Key Design Decisions

1. **No Hierarchical Structure**: Each chunk is stored as an independent object with duplicated metadata
   - Pro: Simpler queries, faster retrieval
   - Con: Metadata duplication increases storage

2. **Fixed Chunk Size with Overlap**: 512 words with 50-word overlap
   - Pro: Preserves context at boundaries
   - Con: Some redundancy in stored text

3. **Manual Vector Management**: Vectors generated by local SentenceTransformer, not Weaviate's built-in vectorizer
   - Pro: Full control, no API costs, works offline
   - Con: Must manage embedding model separately

4. **Flat Metadata Structure**: All metadata at same level
   - Pro: Easy to query and filter
   - Con: No nested relationships (e.g., can't link chunks to parent document)

5. **No Document-Level Index**: Chunks not linked back to parent document object
   - Pro: Simpler schema
   - Con: Can't retrieve full original document easily
