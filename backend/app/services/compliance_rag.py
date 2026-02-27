import json
import os
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from loguru import logger
from app.config import get_settings

settings = get_settings()

_chroma_client = None
_collection = None
_embedder = None


def get_embedder():
    global _embedder
    if _embedder is None:
        logger.info("Loading sentence transformer model...")
        _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedder


def get_chroma_collection():
    global _chroma_client, _collection
    if _collection is not None:
        return _collection

    os.makedirs(settings.chroma_persist_dir, exist_ok=True)
    _chroma_client = chromadb.PersistentClient(path=settings.chroma_persist_dir)

    try:
        _collection = _chroma_client.get_collection("rbi_guidelines")
        logger.info("Loaded existing ChromaDB collection")
    except Exception:
        logger.info("Creating new ChromaDB collection with RBI guidelines...")
        _collection = _chroma_client.create_collection(
            name="rbi_guidelines",
            metadata={"hnsw:space": "cosine"}
        )
        _seed_rbi_guidelines()
    
    return _collection


def _seed_rbi_guidelines():
    """Seed ChromaDB with RBI guidelines from JSON file."""
    guidelines_path = os.path.join(os.path.dirname(__file__), "../data/rbi_guidelines.json")
    with open(guidelines_path, "r") as f:
        data = json.load(f)
    
    embedder = get_embedder()
    guidelines = data["guidelines"]
    
    documents = [g["content"] for g in guidelines]
    ids = [g["id"] for g in guidelines]
    metadatas = [
        {
            "title": g["title"],
            "source": g["source"],
            "circular_ref": g["circular_ref"],
            "year": str(g["year"]),
            "keywords": ",".join(g["keywords"])
        }
        for g in guidelines
    ]
    
    embeddings = embedder.encode(documents).tolist()
    
    _collection.add(
        documents=documents,
        embeddings=embeddings,
        ids=ids,
        metadatas=metadatas
    )
    logger.info(f"Seeded {len(guidelines)} RBI guidelines into ChromaDB")


def retrieve_relevant_guidelines(query: str, n_results: int = 5) -> list[dict]:
    """Retrieve most relevant RBI guidelines for a query."""
    collection = get_chroma_collection()
    embedder = get_embedder()
    
    query_embedding = embedder.encode([query]).tolist()
    
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(n_results, collection.count()),
        include=["documents", "metadatas", "distances"]
    )
    
    guidelines = []
    for i, doc in enumerate(results["documents"][0]):
        guidelines.append({
            "content": doc,
            "metadata": results["metadatas"][0][i],
            "relevance_score": 1 - results["distances"][0][i]
        })
    
    logger.debug(f"Retrieved {len(guidelines)} relevant guidelines for query: {query[:50]}")
    return guidelines


def build_compliance_context(extraction_summary: str) -> str:
    """Build a context string of relevant RBI guidelines for the given loan details."""
    guidelines = retrieve_relevant_guidelines(extraction_summary)
    
    context_parts = []
    for g in guidelines:
        meta = g["metadata"]
        context_parts.append(
            f"[{meta['circular_ref']}] {meta['title']}\n"
            f"Relevance: {g['relevance_score']:.2f}\n"
            f"Content: {g['content']}"
        )
    
    return "\n\n---\n\n".join(context_parts)
