"""
RAG Query Engine using Weaviate, SentenceTransformers, and Ollama.
"""
import os
from typing import Optional, List, Dict
from dotenv import load_dotenv
import weaviate
from sentence_transformers import SentenceTransformer
import requests
import json

# Load environment variables
load_dotenv()


class RFPQueryEngine:
    """Query engine for Nashville Airport Marriott RFP documents."""

    def __init__(
        self,
        weaviate_url: str = None,
        ollama_base_url: str = None,
        ollama_model: str = None,
        embedding_model: str = None,
        class_name: str = "NashvilleRFP"
    ):
        self.weaviate_url = weaviate_url or os.getenv("WEAVIATE_URL", "http://localhost:8080")
        self.ollama_base_url = ollama_base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.ollama_model = ollama_model or os.getenv("OLLAMA_MODEL", "llama3")
        self.embedding_model_name = embedding_model or os.getenv(
            "EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2"
        )
        self.class_name = class_name

        # Initialize components
        self.client = self._initialize_weaviate()
        self._setup_embeddings()
        print(f"✓ Connected to Ollama model: {self.ollama_model}")

    def _initialize_weaviate(self):
        """Initialize Weaviate client."""
        try:
            client = weaviate.Client(url=self.weaviate_url)

            if client.is_ready():
                print(f"✓ Connected to Weaviate at {self.weaviate_url}")
                return client
            else:
                raise ConnectionError("Weaviate is not ready")
        except Exception as e:
            print(f"Error connecting to Weaviate: {e}")
            raise

    def _setup_embeddings(self):
        """Set up embedding model."""
        print(f"Loading embedding model: {self.embedding_model_name}...")
        self.embedding_model = SentenceTransformer(self.embedding_model_name)
        print(f"✓ Loaded embedding model")

    def search_similar(self, query: str, limit: int = 5) -> List[Dict]:
        """Search for similar documents."""
        # Create query embedding
        query_vector = self.embedding_model.encode(query).tolist()

        # Search Weaviate
        result = (
            self.client.query
            .get(self.class_name, ["text", "filename", "document_type", "status", "file_type"])
            .with_near_vector({"vector": query_vector})
            .with_limit(limit)
            .with_additional(["distance"])
            .do()
        )

        # Extract results
        if "data" in result and "Get" in result["data"] and self.class_name in result["data"]["Get"]:
            return result["data"]["Get"][self.class_name]
        return []

    def generate_response(self, query: str, context: str) -> str:
        """Generate response using Ollama."""
        prompt = f"""Based on the Nashville Airport Marriott RFP documents, please answer the following question:

Question: {query}

Context from documents:
{context}

Please provide a detailed, accurate answer based only on the information in the context. If the information is not available in the context, please say so."""

        try:
            response = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": self.ollama_model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=120
            )

            if response.status_code == 200:
                return response.json()["response"]
            else:
                return f"Error: Unable to generate response (status code: {response.status_code})"

        except Exception as e:
            return f"Error generating response: {str(e)}"

    def query(
        self,
        question: str,
        include_sources: bool = True,
        similarity_top_k: int = 5
    ) -> dict:
        """
        Query the RFP documents.

        Args:
            question: The question to ask
            include_sources: Whether to include source documents in response
            similarity_top_k: Number of similar documents to retrieve

        Returns:
            Dictionary with 'answer' and optionally 'sources'
        """
        try:
            # Search for similar documents
            results = self.search_similar(question, limit=similarity_top_k)

            if not results:
                return {
                    "answer": "No relevant documents found.",
                    "question": question,
                    "sources": []
                }

            # Build context from results
            context_parts = []
            for idx, result in enumerate(results, 1):
                text = result.get("text", "")
                filename = result.get("filename", "Unknown")
                context_parts.append(f"[Document {idx} - {filename}]\n{text}\n")

            context = "\n".join(context_parts)

            # Generate response
            answer = self.generate_response(question, context)

            result_dict = {
                "answer": answer,
                "question": question
            }

            if include_sources:
                sources = []
                for result in results:
                    source_info = {
                        "text": result.get("text", "")[:300] + "...",
                        "distance": result.get("_additional", {}).get("distance", 0),
                        "metadata": {
                            "filename": result.get("filename", "Unknown"),
                            "document_type": result.get("document_type", "Unknown"),
                            "status": result.get("status", "Unknown"),
                            "file_type": result.get("file_type", "Unknown"),
                        }
                    }
                    sources.append(source_info)
                result_dict["sources"] = sources

            return result_dict

        except Exception as e:
            return {
                "answer": f"Error processing query: {str(e)}",
                "question": question,
                "error": True
            }

    def query_with_filters(
        self,
        question: str,
        document_type: Optional[str] = None,
        status: Optional[str] = None
    ) -> dict:
        """
        Query with metadata filters (simplified - adds to prompt).

        Args:
            question: The question to ask
            document_type: Filter by document type (request/response/training)
            status: Filter by status (awarded/submitted/reference)
        """
        filter_context = ""
        if document_type:
            filter_context += f" Focus on {document_type} documents."
        if status:
            filter_context += f" Prioritize {status} documents."

        enhanced_question = question + filter_context
        return self.query(enhanced_question)


def main():
    """Test the query engine."""
    print("=" * 60)
    print("Nashville Airport Marriott RFP Query Engine")
    print("=" * 60)

    # Initialize query engine
    print("\n⏳ Initializing query engine...")
    engine = RFPQueryEngine()

    print("\n" + "=" * 60)
    print("✓ Query engine ready!")
    print("=" * 60)

    # Test query
    test_question = "What are the main facilities and amenities at the Nashville Airport Marriott?"
    print(f"\n❓ Test Question: {test_question}")
    print("\n⏳ Querying...")

    result = engine.query(test_question)

    print(f"\n💡 Answer:\n{result['answer']}")

    if 'sources' in result:
        print(f"\n📚 Sources ({len(result['sources'])} documents):")
        for i, source in enumerate(result['sources'], 1):
            print(f"\n  {i}. {source['metadata'].get('filename', 'Unknown')}")
            print(f"     Type: {source['metadata'].get('document_type', 'Unknown')}")
            print(f"     Distance: {source['distance']:.4f}")


if __name__ == "__main__":
    main()
