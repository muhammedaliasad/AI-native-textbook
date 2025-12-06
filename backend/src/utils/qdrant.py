from qdrant_client import QdrantClient
from qdrant_client.http.models import CollectionConfig, VectorParams, Distance
from typing import Optional
from backend.src.utils.config import settings


class QdrantConnection:
    """
    Singleton class to manage Qdrant connection and collection setup
    """
    _instance: Optional['QdrantConnection'] = None
    client: QdrantClient
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.client = QdrantClient(
                url=settings.QDRANT_URL,
                api_key=settings.QDRANT_API_KEY
            )
            cls._instance._ensure_collection_exists()
        return cls._instance

    def _ensure_collection_exists(self):
        """
        Ensures the collection exists in Qdrant with the correct configuration
        """
        try:
            # Try to get collection info
            self.client.get_collection(settings.QDRANT_COLLECTION_NAME)
        except:
            # Collection doesn't exist, create it
            # Vector size for text-embedding-3-small is 1536
            self.client.create_collection(
                collection_name=settings.QDRANT_COLLECTION_NAME,
                vectors_config=VectorParams(size=1536, distance=Distance.COSINE)
            )
            print(f"Created collection: {settings.QDRANT_COLLECTION_NAME}")

    def get_client(self) -> QdrantClient:
        """
        Returns the Qdrant client instance
        """
        return self.client


# Create a global instance
qdrant_connection = QdrantConnection()


def get_qdrant_client() -> QdrantClient:
    """
    Function to get the Qdrant client instance
    """
    return qdrant_connection.get_client()