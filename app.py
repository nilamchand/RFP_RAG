"""
Streamlit web application for Nashville Airport Marriott RFP Query System.
"""
import streamlit as st
from query_engine import RFPQueryEngine
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Nashville Airport Marriott RFP Assistant",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .source-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stButton>button {
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def initialize_query_engine():
    """Initialize the query engine (cached for performance)."""
    try:
        with st.spinner("🔄 Initializing query engine..."):
            engine = RFPQueryEngine()
        return engine, None
    except Exception as e:
        return None, str(e)


def display_source(source, index):
    """Display a source document in a formatted box."""
    with st.expander(f"📄 Source {index}: {source['metadata'].get('filename', 'Unknown')}", expanded=False):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.write(f"**Type:** {source['metadata'].get('document_type', 'Unknown')}")
        with col2:
            st.write(f"**Status:** {source['metadata'].get('status', 'Unknown')}")
        with col3:
            # Distance: lower is better, so convert to relevance score (1 - distance)
            distance = source.get('distance', 0)
            relevance = max(0, 1 - distance)
            st.write(f"**Relevance:** {relevance:.2%}")

        st.markdown("**Excerpt:**")
        st.info(source['text'])


def main():
    """Main application."""

    # Header
    st.markdown('<div class="main-header">🏨 Nashville Airport Marriott RFP Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">AI-powered query system for RFP documents</div>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")

        # Configuration info
        st.subheader("System Information")
        st.info(f"""
        **Vector DB:** Weaviate
        **LLM:** {os.getenv('OLLAMA_MODEL', 'llama2')}
        **Embeddings:** {os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2').split('/')[-1]}
        """)

        st.divider()

        # Query options
        st.subheader("Query Options")
        show_sources = st.checkbox("Show source documents", value=True)
        num_sources = st.slider("Number of sources to retrieve", 1, 10, 5)

        st.divider()

        # Filter options
        st.subheader("Filters (Optional)")
        doc_type_filter = st.selectbox(
            "Document Type",
            ["All", "Request", "Response", "Training"],
            index=0
        )
        status_filter = st.selectbox(
            "Status",
            ["All", "Awarded", "Submitted", "Reference"],
            index=0
        )

        st.divider()

        # Sample questions
        st.subheader("💡 Sample Questions")
        sample_questions = [
            "What are the room rates for the Nashville Airport Marriott?",
            "What meeting facilities are available?",
            "What are the food and beverage options?",
            "What is the hotel's cancellation policy?",
            "What transportation services does the hotel provide?",
            "What are the check-in and check-out times?",
        ]

        st.markdown("Click to use:")
        for i, question in enumerate(sample_questions):
            if st.button(f"📝 {question}", key=f"sample_{i}"):
                st.session_state.sample_question = question

    # Initialize query engine
    engine, error = initialize_query_engine()

    if error:
        st.error(f"❌ Failed to initialize query engine: {error}")
        st.info("""
        **Troubleshooting:**
        1. Make sure Weaviate is running (see README)
        2. Make sure Ollama is installed and running
        3. Make sure documents have been indexed
        """)
        return

    st.success("✅ Query engine initialized successfully!")

    # Main query interface
    st.header("🔍 Ask a Question")

    # Use sample question if selected
    default_question = ""
    if hasattr(st.session_state, 'sample_question'):
        default_question = st.session_state.sample_question
        delattr(st.session_state, 'sample_question')

    # Query input
    query_input = st.text_area(
        "Enter your question about the Nashville Airport Marriott:",
        value=default_question,
        height=100,
        placeholder="e.g., What are the hotel's meeting room capacities?"
    )

    # Query button
    if st.button("🚀 Submit Query", type="primary"):
        if not query_input.strip():
            st.warning("⚠️ Please enter a question.")
            return

        with st.spinner("🤔 Thinking..."):
            # Apply filters if selected
            doc_type = None if doc_type_filter == "All" else doc_type_filter.lower()
            status = None if status_filter == "All" else status_filter.lower()

            # Query the engine
            if doc_type or status:
                result = engine.query_with_filters(query_input, doc_type, status)
            else:
                result = engine.query(
                    query_input,
                    include_sources=show_sources,
                    similarity_top_k=num_sources
                )

        # Display results
        if result.get("error"):
            st.error(f"❌ {result['answer']}")
            return

        # Answer
        st.header("💡 Answer")
        st.markdown(result['answer'])

        # Sources
        if show_sources and 'sources' in result and result['sources']:
            st.divider()
            st.header(f"📚 Source Documents ({len(result['sources'])})")

            for i, source in enumerate(result['sources'][:num_sources], 1):
                display_source(source, i)

    # Chat history section
    st.divider()
    with st.expander("ℹ️ About this System"):
        st.markdown("""
        This AI-powered assistant helps you query historical RFP documents for the Nashville Airport Marriott.

        **Features:**
        - 📄 Searches through 92+ PDF documents and training materials
        - 🤖 Uses local AI (Ollama) for privacy and cost-efficiency
        - 🔍 Provides source citations for transparency
        - ⚡ Fast vector-based semantic search

        **Document Types:**
        - **Request**: Original RFP request documents
        - **Response**: Hotel's response documents
        - **Training**: Comprehensive training Q&A materials

        **Status Types:**
        - **Awarded**: Successfully won RFPs
        - **Submitted**: Submitted proposals
        - **Reference**: Training and reference materials

        **Tips for best results:**
        - Be specific in your questions
        - Ask one question at a time
        - Use the filters to narrow down results
        - Review source documents for context
        """)


if __name__ == "__main__":
    main()
