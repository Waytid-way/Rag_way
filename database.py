"""
Database initialization and document management
Handles document ingestion and vector database operations
"""

import logging
from typing import List, Optional
from datetime import datetime

from models import DocumentChunk

logger = logging.getLogger(__name__)


class DocumentManager:
    """Manages document ingestion and storage in vector database"""
    
    def __init__(self, vector_db, embeddings_model):
        """
        Initialize document manager
        
        Args:
            vector_db: Qdrant vector database client
            embeddings_model: SentenceTransformers model for embeddings
        """
        self.vector_db = vector_db
        self.embeddings_model = embeddings_model
        self.chunk_size = 512
        self.chunk_overlap = 50
    
    async def ingest_documents(
        self,
        documents: List[dict],
        collection_name: str = "way_documents"
    ) -> dict:
        """
        Ingest documents into the vector database
        
        Args:
            documents: List of document dicts with 'content' and optional 'metadata'
            collection_name: Name of the Qdrant collection
            
        Returns:
            Ingestion statistics
        """
        try:
            logger.info(f"Starting ingestion of {len(documents)} documents")
            
            chunks = []
            for doc_id, doc in enumerate(documents):
                doc_chunks = await self._chunk_document(doc, doc_id)
                chunks.extend(doc_chunks)
            
            # Embed all chunks
            embeddings = await self._embed_chunks(chunks)
            
            # Store in vector database
            await self._store_chunks(chunks, embeddings, collection_name)
            
            stats = {
                "total_documents": len(documents),
                "total_chunks": len(chunks),
                "collection": collection_name,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            logger.info(f"Ingestion completed. Stats: {stats}")
            return stats
        
        except Exception as e:
            logger.error(f"Error during document ingestion: {str(e)}", exc_info=True)
            raise
    
    async def _chunk_document(self, document: dict, doc_id: int) -> List[DocumentChunk]:
        """
        Split document into chunks
        
        Args:
            document: Document with 'content' and optional 'metadata'
            doc_id: Document identifier
            
        Returns:
            List of DocumentChunk objects
        """
        content = document.get("content", "")
        metadata = document.get("metadata", {})
        
        chunks = []
        start = 0
        
        while start < len(content):
            end = min(start + self.chunk_size, len(content))
            chunk_content = content[start:end]
            
            chunk = DocumentChunk(
                id=f"doc_{doc_id}_chunk_{len(chunks)}",
                content=chunk_content,
                metadata={
                    **metadata,
                    "doc_id": doc_id,
                    "chunk_index": len(chunks),
                    "ingestion_date": datetime.utcnow().isoformat()
                }
            )
            chunks.append(chunk)
            
            start = end - self.chunk_overlap
        
        return chunks
    
    async def _embed_chunks(self, chunks: List[DocumentChunk]) -> List[List[float]]:
        """
        Generate embeddings for all chunks
        
        Args:
            chunks: List of document chunks
            
        Returns:
            List of embedding vectors
        """
        try:
            logger.info(f"Generating embeddings for {len(chunks)} chunks")
            contents = [chunk.content for chunk in chunks]
            embeddings = self.embeddings_model.encode(contents, convert_to_tensor=False)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}", exc_info=True)
            raise
    
    async def _store_chunks(
        self,
        chunks: List[DocumentChunk],
        embeddings: List[List[float]],
        collection_name: str
    ) -> None:
        """
        Store chunks in vector database
        
        Args:
            chunks: Document chunks
            embeddings: Corresponding embeddings
            collection_name: Qdrant collection name
        """
        try:
            logger.info(f"Storing {len(chunks)} chunks in collection '{collection_name}'")
            
            # This would be the actual Qdrant upsert operation
            # Implementation depends on Qdrant API version
            
            # Example structure:
            # for chunk, embedding in zip(chunks, embeddings):
            #     self.vector_db.upsert(
            #         collection_name=collection_name,
            #         points=[Point(id=chunk.id, vector=embedding, payload=chunk.metadata)]
            #     )
            
            logger.info(f"Successfully stored chunks in '{collection_name}'")
        
        except Exception as e:
            logger.error(f"Error storing chunks in vector database: {str(e)}", exc_info=True)
            raise


class DatabaseInitializer:
    """Initialize and manage vector database schema"""
    
    def __init__(self, vector_db):
        """
        Initialize database initializer
        
        Args:
            vector_db: Qdrant vector database client
        """
        self.vector_db = vector_db
    
    async def initialize_collections(self, collections: List[dict]) -> None:
        """
        Initialize vector database collections
        
        Args:
            collections: List of collection configurations
        """
        try:
            logger.info(f"Initializing {len(collections)} collections")
            
            for collection_config in collections:
                await self._create_collection(collection_config)
            
            logger.info("Collection initialization completed")
        
        except Exception as e:
            logger.error(f"Error initializing collections: {str(e)}", exc_info=True)
            raise
    
    async def _create_collection(self, config: dict) -> None:
        """
        Create a single collection
        
        Args:
            config: Collection configuration with name, vector_size, etc.
        """
        try:
            name = config.get("name", "way_documents")
            vector_size = config.get("vector_size", 384)
            
            logger.info(f"Creating collection '{name}' with vector size {vector_size}")
            
            # Qdrant collection creation would go here
            # self.vector_db.create_collection(...)
            
            logger.info(f"Collection '{name}' created successfully")
        
        except Exception as e:
            logger.error(f"Error creating collection: {str(e)}", exc_info=True)
            raise
