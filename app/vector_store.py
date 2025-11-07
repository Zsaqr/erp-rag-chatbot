import chromadb
from sentence_transformers import SentenceTransformer
from typing import List, Dict
import os

class VectorStoreManager:
    """Manage vector embeddings and retrieval using ChromaDB"""
    
    def __init__(self):
        # Initialize ChromaDB (new API)
        self.client = chromadb.PersistentClient(path="./data/chroma_db")
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="erp_documents",
            metadata={"description": "ERP knowledge base"}
        )
        
        # Initialize embedding model (lightweight and fast)
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        print("✅ Vector Store initialized")
    
    def add_documents(self, texts: List[str], metadatas: List[Dict], doc_name: str):
        """Add document chunks to vector store"""
        
        # Generate embeddings
        embeddings = self.embedding_model.encode(texts).tolist()
        
        # Generate unique IDs
        ids = [f"{doc_name}_chunk_{i}" for i in range(len(texts))]
        
        # Add to ChromaDB
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        print(f"✅ Added {len(texts)} chunks from {doc_name}")
        
        return len(texts)
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """Search for relevant documents"""
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query]).tolist()
        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k
        )
        
        # Format results
        retrieved_docs = []
        
        if results['documents'] and len(results['documents'][0]) > 0:
            for i in range(len(results['documents'][0])):
                retrieved_docs.append({
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'score': 1 - results['distances'][0][i],  # Convert distance to similarity
                })
        
        return retrieved_docs
    
    def get_stats(self) -> Dict:
        """Get vector store statistics"""
        count = self.collection.count()
        return {
            "total_chunks": count,
            "collection_name": self.collection.name
        }

# Create global instance
vector_store = VectorStoreManager()