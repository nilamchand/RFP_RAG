"""
Index documents into Weaviate using direct integration.
"""
import os
from pathlib import Path
from typing import List, Dict
from dotenv import load_dotenv
import weaviate
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
from document_processor import DocumentProcessor

# Load environment variables
load_dotenv()


class WeaviateIndexer:
    """Index documents into Weaviate vector database."""

    def __init__(
        self,
        weaviate_url: str = None,
        embedding_model: str = None
    ):
        self.weaviate_url = weaviate_url or os.getenv("WEAVIATE_URL", "http://localhost:8080")
        self.embedding_model_name = embedding_model or os.getenv(
            "EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2"
        )

        # Initialize Weaviate client
        self.client = self._initialize_client()

        # Initialize embedding model
        print(f"Loading embedding model: {self.embedding_model_name}...")
        self.embedding_model = SentenceTransformer(self.embedding_model_name)
        print(f"✓ Loaded embedding model")

    def _initialize_client(self):
        """Initialize Weaviate client."""
        try:
            client = weaviate.Client(url=self.weaviate_url)

            # Test connection
            if client.is_ready():
                print(f"✓ Connected to Weaviate at {self.weaviate_url}")
                return client
            else:
                raise ConnectionError("Weaviate is not ready")
        except Exception as e:
            print(f"Error connecting to Weaviate: {e}")
            raise

    def create_schema(self, class_name: str = "NashvilleRFP"):
        """Create Weaviate schema if it doesn't exist."""
        try:
            # Delete existing class if it exists
            if self.client.schema.exists(class_name):
                print(f"Deleting existing class: {class_name}")
                self.client.schema.delete_class(class_name)

            # Create new class
            class_obj = {
                "class": class_name,
                "description": "Nashville Airport Marriott RFP documents",
                "vectorizer": "none",  # We'll provide vectors manually
                "properties": [
                    {
                        "name": "text",
                        "dataType": ["text"],
                        "description": "Document text content",
                    },
                    {
                        "name": "filename",
                        "dataType": ["text"],
                        "description": "Original filename",
                    },
                    {
                        "name": "document_type",
                        "dataType": ["text"],
                        "description": "Type: request, response, or training",
                    },
                    {
                        "name": "status",
                        "dataType": ["text"],
                        "description": "Status: awarded, submitted, or reference",
                    },
                    {
                        "name": "file_type",
                        "dataType": ["text"],
                        "description": "File type: pdf or docx",
                    },
                ],
            }

            self.client.schema.create_class(class_obj)
            print(f"✓ Created schema for class: {class_name}")
        except Exception as e:
            print(f"Error creating schema: {e}")
            raise

    def chunk_text(self, text: str, chunk_size: int = 512, overlap: int = 50) -> List[str]:
        """Split text into chunks."""
        words = text.split()
        chunks = []

        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk:
                chunks.append(chunk)

        return chunks

    def index_documents(
        self,
        documents_path: str = ".",
        class_name: str = "NashvilleRFP",
        batch_size: int = 10
    ):
        """Process and index all documents."""
        # Process documents
        processor = DocumentProcessor(documents_path)
        doc_data = processor.process_all_documents()

        if not doc_data:
            raise ValueError("No documents found to index")

        print(f"\n✓ Processed {len(doc_data)} documents")
        print(f"\n⏳ Creating embeddings and indexing...")
        print(f"   This will process documents in chunks and may take 10-20 minutes...")

        # Configure batch
        self.client.batch.configure(batch_size=batch_size)

        total_chunks = 0

        with self.client.batch as batch:
            for doc in tqdm(doc_data, desc="Indexing documents"):
                # Chunk the document
                chunks = self.chunk_text(doc["text"])

                for chunk_idx, chunk in enumerate(chunks):
                    # Create embedding
                    embedding = self.embedding_model.encode(chunk).tolist()

                    # Create data object
                    data_object = {
                        "text": chunk,
                        "filename": doc["filename"],
                        "document_type": doc["document_type"],
                        "status": doc["status"],
                        "file_type": doc["file_type"],
                    }

                    # Add to batch
                    batch.add_data_object(
                        data_object=data_object,
                        class_name=class_name,
                        vector=embedding
                    )

                    total_chunks += 1

        print(f"\n✓ Successfully indexed {len(doc_data)} documents ({total_chunks} chunks) into Weaviate!")


def main():
    """Main indexing function."""
    print("=" * 60)
    print("Nashville Airport Marriott RFP Indexing System")
    print("=" * 60)

    # Initialize indexer
    indexer = WeaviateIndexer()

    # Create schema
    print("\n📋 Creating Weaviate schema...")
    indexer.create_schema()

    # Index documents
    print("\n📚 Processing and indexing documents...")
    indexer.index_documents()

    print("\n" + "=" * 60)
    print("✓ Indexing complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
