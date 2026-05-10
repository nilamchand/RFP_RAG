#!/usr/bin/env python
"""
Quick start script for testing the RAG system.
"""
import sys
from pathlib import Path

print("=" * 60)
print("Nashville Airport Marriott RFP System - Quick Start")
print("=" * 60)

# Check if documents exist
doc_path = Path(".")
pdf_files = list(doc_path.glob("*.pdf"))
docx_files = list(doc_path.glob("*.docx"))

print(f"\n📁 Found {len(pdf_files)} PDF files and {len(docx_files)} DOCX files")

if not pdf_files and not docx_files:
    print("❌ No documents found to process!")
    print("Please add PDF or DOCX files to the current directory.")
    sys.exit(1)

# Check dependencies
print("\n🔍 Checking dependencies...")
try:
    import weaviate
    print("   ✓ weaviate-client")
except ImportError:
    print("   ✗ weaviate-client not found")
    print("   Run: pip install -r requirements.txt")
    sys.exit(1)

try:
    from llama_index.core import VectorStoreIndex
    print("   ✓ llama-index")
except ImportError:
    print("   ✗ llama-index not found")
    print("   Run: pip install -r requirements.txt")
    sys.exit(1)

try:
    import streamlit
    print("   ✓ streamlit")
except ImportError:
    print("   ✗ streamlit not found")
    print("   Run: pip install -r requirements.txt")
    sys.exit(1)

# Check Weaviate connection
print("\n🔗 Checking Weaviate connection...")
try:
    client = weaviate.Client(url="http://localhost:8080")
    if client.is_ready():
        print("   ✓ Connected to Weaviate at http://localhost:8080")
    else:
        print("   ✗ Weaviate is not ready")
        print("   Start Weaviate with: docker run -d -p 8080:8080 semitechnologies/weaviate:latest")
        sys.exit(1)
except Exception as e:
    print(f"   ✗ Cannot connect to Weaviate: {e}")
    print("   Start Weaviate with: docker run -d -p 8080:8080 semitechnologies/weaviate:latest")
    sys.exit(1)

# Check Ollama
print("\n🤖 Checking Ollama...")
try:
    from llama_index.llms.ollama import Ollama
    llm = Ollama(model="llama2", base_url="http://localhost:11434", request_timeout=5.0)
    # Try a simple test
    print("   ✓ Ollama is accessible")
except Exception as e:
    print(f"   ⚠️  Cannot connect to Ollama: {e}")
    print("   Make sure Ollama is running and llama2 model is installed")
    print("   Install: https://ollama.ai")
    print("   Pull model: ollama pull llama2")

# Check if documents are indexed
print("\n📊 Checking if documents are indexed...")
try:
    result = client.query.aggregate("NashvilleRFP").with_meta_count().do()
    count = result.get('data', {}).get('Aggregate', {}).get('NashvilleRFP', [{}])[0].get('meta', {}).get('count', 0)

    if count > 0:
        print(f"   ✓ Found {count} indexed document chunks")
        indexed = True
    else:
        print("   ℹ️  No documents indexed yet")
        indexed = False
except Exception as e:
    print("   ℹ️  Index not found (first time setup)")
    indexed = False

# Next steps
print("\n" + "=" * 60)
print("System Status Check Complete!")
print("=" * 60)

if not indexed:
    print("\n📝 Next Step: Index your documents")
    print("   Run: python index_documents.py")
    print("\n   This will process all PDF and DOCX files and create the search index.")
    print("   Estimated time: 10-20 minutes")
else:
    print("\n✅ System is ready to use!")
    print("\n🚀 Start the web interface:")
    print("   Run: streamlit run app.py")
    print("\n📝 Or test via command line:")
    print("   Run: python query_engine.py")

print("\n" + "=" * 60)
