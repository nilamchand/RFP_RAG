# Database Structure - Real Example

## Real File Processing Example

Let's trace one actual file through the entire system:

### Input File
```
Filename: Nashville_Airport_Marriott_09c7178b-72cf-4970-b248-06d41cff1cc7_request_awarded.pdf
Size: 81,496 bytes (81 KB)
Location: /Users/nilamchandjain/Documents/rag/nashville/
```

## Step 1: Metadata Extraction

```python
# Parsing the filename
filename = "Nashville_Airport_Marriott_09c7178b-72cf-4970-b248-06d41cff1cc7_request_awarded.pdf"

# Extracted metadata:
metadata = {
    "filename": "Nashville_Airport_Marriott_09c7178b-72cf-4970-b248-06d41cff1cc7_request_awarded.pdf",
    "document_type": "request",      # Found "request" in filename
    "status": "awarded",             # Found "awarded" in filename
    "file_type": "pdf"               # Extension is .pdf
}
```

## Step 2: Text Extraction

```
Original PDF → PyMuPDF extraction → Raw text (example snippet):

"REQUEST FOR PROPOSAL
HOTEL ACCOMMODATIONS AND MEETING FACILITIES

The Nashville Convention Center is soliciting proposals from qualified
hotels to provide accommodations and meeting space for various conferences
and events throughout 2024-2025.

GENERAL REQUIREMENTS:
- Minimum 200 guest rooms
- At least 5,000 square feet of flexible meeting space
- Complimentary high-speed internet access
- On-site restaurant and bar
- Fitness center and business center
..."

Total extracted text: ~3,500 words
```

## Step 3: Chunking

```
Original Text (3,500 words) → Split into chunks

Chunk Strategy:
- Chunk size: 512 words
- Overlap: 50 words
- Result: ~7-8 chunks

┌─────────────────────────────────────────────────────────┐
│                    CHUNK BREAKDOWN                      │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Chunk 1: Words 0 → 512                                │
│  "REQUEST FOR PROPOSAL                                 │
│   HOTEL ACCOMMODATIONS AND MEETING FACILITIES          │
│   The Nashville Convention Center is soliciting..."    │
│                                                         │
│  Chunk 2: Words 463 → 974      (50-word overlap)      │
│  "...proposals from qualified hotels to provide        │
│   accommodations and meeting space for various..."     │
│                                                         │
│  Chunk 3: Words 925 → 1436     (50-word overlap)      │
│  "...conferences and events throughout 2024-2025.      │
│   GENERAL REQUIREMENTS: Minimum 200 guest rooms..."    │
│                                                         │
│  ... (continues)                                       │
│                                                         │
│  Chunk 7: Words 2,989 → 3,500  (final chunk)          │
│  "...questions please contact John Smith at            │
│   john.smith@nashville.gov or (615) 555-0123."        │
└─────────────────────────────────────────────────────────┘
```

## Step 4: Vector Embedding

```
Each chunk → SentenceTransformer → 384-dimensional vector

Chunk 1 Text:
"REQUEST FOR PROPOSAL HOTEL ACCOMMODATIONS..."

                    ↓ [SentenceTransformer]

Vector 1 (384 dimensions):
[
  0.0234, -0.1234,  0.5678, -0.2345,  0.8901, -0.3456,
  0.6789, -0.1234,  0.4567, -0.7890,  0.2345,  0.9012,
  ...
  -0.4321,  0.7654, -0.0987,  0.5432  // 384 total values
]

This vector captures the semantic meaning of the text chunk
```

## Step 5: Storage in Weaviate

```json
// Class: NashvilleRFP

// Object 1 (from Chunk 1)
{
  "id": "8e9f7a6b-5c4d-3e2f-1a0b-9c8d7e6f5a4b",
  "class": "NashvilleRFP",
  "properties": {
    "text": "REQUEST FOR PROPOSAL HOTEL ACCOMMODATIONS AND MEETING FACILITIES The Nashville Convention Center is soliciting proposals from qualified hotels to provide accommodations and meeting space for various conferences...",
    "filename": "Nashville_Airport_Marriott_09c7178b-72cf-4970-b248-06d41cff1cc7_request_awarded.pdf",
    "document_type": "request",
    "status": "awarded",
    "file_type": "pdf"
  },
  "vector": [0.0234, -0.1234, 0.5678, ..., 0.5432]
}

// Object 2 (from Chunk 2)
{
  "id": "7d8e6f5a-4b3c-2d1e-0f9a-8b7c6d5e4f3a",
  "class": "NashvilleRFP",
  "properties": {
    "text": "...proposals from qualified hotels to provide accommodations and meeting space for various conferences and events throughout 2024-2025. GENERAL REQUIREMENTS: Minimum 200 guest rooms At least 5,000 square feet...",
    "filename": "Nashville_Airport_Marriott_09c7178b-72cf-4970-b248-06d41cff1cc7_request_awarded.pdf",
    "document_type": "request",
    "status": "awarded",
    "file_type": "pdf"
  },
  "vector": [0.1345, -0.2456, 0.6789, ..., 0.4321]
}

// ... Objects 3-7 with similar structure
```

## Complete Database View

```
┌──────────────────────────────────────────────────────────────────┐
│                    WEAVIATE DATABASE                             │
│                  Class: "NashvilleRFP"                           │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  From file: ...09c7178b..._request_awarded.pdf (7 objects)     │
│  ├─ Object ID: 8e9f7a6b... [Chunk 1 + Vector + Metadata]       │
│  ├─ Object ID: 7d8e6f5a... [Chunk 2 + Vector + Metadata]       │
│  ├─ Object ID: 6c5d4e3f... [Chunk 3 + Vector + Metadata]       │
│  ├─ Object ID: 5b4c3d2e... [Chunk 4 + Vector + Metadata]       │
│  ├─ Object ID: 4a3b2c1d... [Chunk 5 + Vector + Metadata]       │
│  ├─ Object ID: 3f2e1d0c... [Chunk 6 + Vector + Metadata]       │
│  └─ Object ID: 2e1d0c9b... [Chunk 7 + Vector + Metadata]       │
│                                                                  │
│  From file: ...1e6aa41a..._response_awarded.pdf (8 objects)    │
│  ├─ Object ID: 1d0c9b8a...                                     │
│  ├─ Object ID: 0c9b8a7f...                                     │
│  └─ ... (6 more objects)                                       │
│                                                                  │
│  From file: ...1fbf7ac8..._request_awarded.pdf (9 objects)     │
│  From file: ...13d4fee3..._request_submitted.pdf (11 objects)  │
│  From file: ...13d4fee3..._response_submitted.pdf (12 objects) │
│  ...                                                            │
│  (92 total files = ~3,500-5,000 total objects)                 │
└──────────────────────────────────────────────────────────────────┘
```

## Query Example: Finding Relevant Chunks

```
USER QUERY: "What are the meeting room requirements?"

Step 1: Convert query to vector
┌────────────────────────────────────┐
│ Query Text → SentenceTransformer  │
│ Result: Query Vector (384D)       │
│ [0.0567, -0.2341, ...]            │
└────────────────────────────────────┘

Step 2: Weaviate Vector Search
┌────────────────────────────────────────────────────────────┐
│ Compare query vector against all 3,500+ stored vectors    │
│                                                            │
│ Similarity Calculation (Cosine Distance):                 │
│                                                            │
│ Object 8e9f7a6b (Chunk 1 from request_awarded.pdf)       │
│ └─ Distance: 0.89 (low = more similar)                   │
│                                                            │
│ Object 6c5d4e3f (Chunk 3 from request_awarded.pdf)       │
│ └─ Distance: 0.12 (HIGH MATCH! Contains requirements)    │
│                                                            │
│ Object 3a4b5c6d (Chunk 2 from different response.pdf)    │
│ └─ Distance: 0.18 (good match)                           │
│                                                            │
│ ... (check all objects)                                   │
└────────────────────────────────────────────────────────────┘

Step 3: Return Top 5 Matches
┌────────────────────────────────────────────────────────────┐
│ SEARCH RESULTS (sorted by distance, lowest first)         │
├────────────────────────────────────────────────────────────┤
│                                                            │
│ 1. Distance: 0.12                                         │
│    Text: "...GENERAL REQUIREMENTS: Minimum 200 guest..."  │
│    File: ...request_awarded.pdf                           │
│    Type: request, Status: awarded                         │
│                                                            │
│ 2. Distance: 0.18                                         │
│    Text: "...Our hotel offers 15,000 sq ft of meeting..." │
│    File: ...response_submitted.pdf                        │
│    Type: response, Status: submitted                      │
│                                                            │
│ 3. Distance: 0.21                                         │
│    Text: "...flexible meeting space including..."         │
│    File: ...response_awarded.pdf                          │
│    Type: response, Status: awarded                        │
│                                                            │
│ 4. Distance: 0.24                                         │
│    Text: "...conference facilities must include..."       │
│    File: ...request_submitted.pdf                         │
│    Type: request, Status: submitted                       │
│                                                            │
│ 5. Distance: 0.27                                         │
│    Text: "...meeting rooms are equipped with AV..."       │
│    File: ...response_submitted.pdf                        │
│    Type: response, Status: submitted                      │
└────────────────────────────────────────────────────────────┘

Step 4: Build Context for LLM
┌────────────────────────────────────────────────────────────┐
│ Context = Concatenate top 5 results:                      │
│                                                            │
│ [Document 1 - request_awarded.pdf]                        │
│ ...GENERAL REQUIREMENTS: Minimum 200 guest rooms...       │
│                                                            │
│ [Document 2 - response_submitted.pdf]                     │
│ ...Our hotel offers 15,000 sq ft of meeting space...     │
│                                                            │
│ [Document 3 - response_awarded.pdf]                       │
│ ...flexible meeting space including Grand Ballroom...     │
│                                                            │
│ (etc.)                                                     │
└────────────────────────────────────────────────────────────┘

Step 5: Send to Ollama
┌────────────────────────────────────────────────────────────┐
│ Prompt Template:                                          │
│                                                            │
│ "Based on the Nashville Airport Marriott RFP documents,  │
│  please answer the following question:                    │
│                                                            │
│  Question: What are the meeting room requirements?        │
│                                                            │
│  Context from documents:                                   │
│  [Context text from top 5 results...]                     │
│                                                            │
│  Please provide a detailed, accurate answer based only    │
│  on the information in the context."                      │
└────────────────────────────────────────────────────────────┘

Step 6: LLM Response
┌────────────────────────────────────────────────────────────┐
│ "Based on the RFP documents, the meeting room            │
│  requirements include:                                     │
│                                                            │
│  - Minimum of 5,000 square feet of flexible meeting      │
│    space                                                   │
│  - Multiple breakout rooms for smaller groups             │
│  - Grand Ballroom with capacity for 500+ attendees       │
│  - Full AV capabilities in all meeting rooms              │
│  - Complimentary WiFi throughout meeting spaces           │
│  - On-site technical support                              │
│                                                            │
│  The Nashville Airport Marriott offers 15,000 square     │
│  feet of meeting space that exceeds these requirements."  │
└────────────────────────────────────────────────────────────┘
```

## Storage Size Analysis

```
┌──────────────────────────────────────────────────────────────┐
│              STORAGE BREAKDOWN PER DOCUMENT                  │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Original PDF: 81 KB                                        │
│                                                              │
│  After Processing in Weaviate:                              │
│                                                              │
│  Text Storage (7 chunks × ~2KB each)        ≈ 14 KB        │
│  Vector Storage (7 vectors × 384 × 4 bytes) ≈ 11 KB        │
│  Metadata Storage (7 objects × ~0.5KB)      ≈  4 KB        │
│  Weaviate Overhead (indexing, etc.)         ≈ 10 KB        │
│                                             ────────        │
│  Total per document in Weaviate:            ≈ 39 KB        │
│                                                              │
│  For 92 documents:                                          │
│  Original PDFs:        ~9 MB                                │
│  In Weaviate:          ~3.6 MB (compressed + indexed)      │
│  With vectors:         ~4.0 MB total                       │
└──────────────────────────────────────────────────────────────┘

Note: Weaviate uses compression and efficient indexing structures,
so actual disk usage may be lower.
```

## Metadata Distribution in Your Database

```
Based on your 92 files:

┌─────────────────────────────────────────────────────────┐
│            DOCUMENT TYPE DISTRIBUTION                   │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  request    ████████████████████████   46 files (50%)  │
│  response   ████████████████████████   46 files (50%)  │
│  training   █                           1 file   (1%)  │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│               STATUS DISTRIBUTION                       │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  awarded    ████████      11 pairs (24%)               │
│  submitted  ████████████████████████████  36 pairs     │
│  reference  █              1 file (training doc)        │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│          TYPICAL UUID PATTERNS IN FILENAMES             │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Nashville_Airport_Marriott_[UUID]_[type]_[status].pdf │
│                                 │       │        │      │
│                                 │       │        └─ Status      │
│                                 │       └─ request/response    │
│                                 └─ Unique identifier           │
│                                                         │
│  Each UUID represents a unique RFP event                │
│  Each event has both request AND response files         │
└─────────────────────────────────────────────────────────┘
```

## Object Relationships

```
Important Note: Objects are NOT hierarchically linked

┌─────────────────────────────────────────────────────────┐
│  FLAT STRUCTURE (Current Implementation)                │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Object 1: Chunk 1 + All Metadata                      │
│  Object 2: Chunk 2 + All Metadata (duplicated)         │
│  Object 3: Chunk 3 + All Metadata (duplicated)         │
│  ...                                                    │
│                                                         │
│  ✓ Fast retrieval (no joins needed)                    │
│  ✓ Simple queries                                       │
│  ✗ Metadata duplication                                │
│  ✗ No parent-child relationships                        │
└─────────────────────────────────────────────────────────┘

Alternative (Not Implemented):

┌─────────────────────────────────────────────────────────┐
│  HIERARCHICAL STRUCTURE (Possible Enhancement)          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Document Object (parent)                               │
│  └─ Contains: filename, type, status                    │
│      └─ References: [Chunk1, Chunk2, Chunk3...]        │
│                                                         │
│  Chunk Objects (children)                               │
│  ├─ Chunk 1: text + vector + ref to parent             │
│  ├─ Chunk 2: text + vector + ref to parent             │
│  └─ Chunk 3: text + vector + ref to parent             │
│                                                         │
│  ✓ No metadata duplication                              │
│  ✓ Can retrieve full documents                          │
│  ✗ More complex queries                                 │
│  ✗ Requires joins/cross-references                      │
└─────────────────────────────────────────────────────────┘
```

## Performance Characteristics

```
┌──────────────────────────────────────────────────────────┐
│              QUERY PERFORMANCE PROFILE                   │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Query Embedding Generation:       ~50-100ms            │
│  Weaviate Vector Search:           ~100-300ms           │
│  Context Building:                 ~10ms                │
│  Ollama LLM Generation:            ~5-15 seconds        │
│                                    ─────────            │
│  Total Query Time:                 ~5-16 seconds        │
│                                                          │
│  Bottleneck: LLM generation (Ollama on CPU)             │
│  Solution: Use GPU or faster model (mistral vs llama3)  │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│              INDEXING PERFORMANCE PROFILE                │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Document Text Extraction:     ~1-2 sec/doc             │
│  Chunking:                     ~100ms/doc               │
│  Embedding Generation:         ~500ms/chunk             │
│  Weaviate Upload:              ~50ms/chunk              │
│                                                          │
│  For 92 docs × ~40 chunks avg = 3,680 chunks            │
│  Total Indexing Time:          ~10-20 minutes           │
│                                                          │
│  Bottleneck: Embedding generation (CPU-bound)            │
│  Solution: Use GPU or batch processing                   │
└──────────────────────────────────────────────────────────┘
```
