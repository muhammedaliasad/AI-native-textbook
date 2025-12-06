# Upload to vector DB for ingestion pipeline

from typing import List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.http.models import PointStruct, VectorParams, Distance
import uuid


class Uploader:
    """
    Uploads embedded content to Qdrant vector database
    """
    
    def __init__(self, qdrant_url: str, qdrant_api_key: str, collection_name: str = "book_vectors"):
        self.client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
        self.collection_name = collection_name
        self._ensure_collection_exists()

    def _ensure_collection_exists(self):
        """
        Ensures the collection exists in Qdrant
        """
        try:
            # Try to get collection info
            self.client.get_collection(self.collection_name)
        except:
            # Collection doesn't exist, create it
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=1536, distance=Distance.COSINE)  # Default for OpenAI embeddings
            )

    def upload_chunks(self, texts: List[str], embeddings: List[List[float]], metadata: List[Dict[str, Any]] = None):
        """
        Uploads text chunks with their embeddings to Qdrant
        """
        if metadata is None:
            metadata = [{}] * len(texts)
        
        # Prepare points for upload
        points = []
        for i, (text, embedding, meta) in enumerate(zip(texts, embeddings, metadata)):
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "text": text,
                    "source": meta.get("source", "unknown"),
                    "chunk_id": meta.get("chunk_id", i),
                    **{k: v for k, v in meta.items() if k not in ["source", "chunk_id"]}  # Include other metadata
                }
            )
            points.append(point)
        
        # Upload points to collection
        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )
        
        return len(points)