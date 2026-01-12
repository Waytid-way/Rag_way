#!/usr/bin/env python3
"""
Script to load sample KB data into Qdrant vector database
Usage: python load_sample_data.py
"""

import json
import asyncio
import logging
from typing import List
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def load_sample_data(qdrant_url: str = "http://localhost:6333"):
    """
    Load sample KB data into Qdrant
    
    Args:
        qdrant_url: Qdrant server URL
    """
    try:
        # Import database module
        from database import DocumentManager
        from models import DocumentChunk
        
        logger.info("Initializing DocumentManager...")
        manager = DocumentManager()
        await manager.initialize()
        
        # Load sample data from JSON
        logger.info("Loading sample KB data from file...")
        with open('sample_kb_data.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        documents = data.get('documents', [])
        logger.info(f"Found {len(documents)} documents to load")
        
        # Create DocumentChunks from sample data
        chunks: List[DocumentChunk] = []
        for doc in documents:
            chunk = DocumentChunk(
                id=doc['doc_id'],
                content=doc['content'],
                metadata={
                    'doc_id': doc['doc_id'],
                    'title': doc['title'],
                    'url': doc['url'],
                    'category': doc['category'],
                    **doc.get('metadata', {})
                }
            )
            chunks.append(chunk)
            logger.debug(f"Created chunk: {doc['doc_id']} - {doc['title']}")
        
        # Ingest chunks into vector database
        logger.info(f"Ingesting {len(chunks)} chunks into Qdrant...")
        await manager.ingest_documents(chunks)
        
        logger.info("✅ Successfully loaded all sample KB data!")
        logger.info(f"Collection statistics:")
        logger.info(f"  - Documents: {len(documents)}")
        logger.info(f"  - Categories: HR, Accounting, IT, General")
        logger.info(f"  - Ready for queries")
        
        # Print summary
        print("\n" + "="*60)
        print("SAMPLE KB DATA LOADED SUCCESSFULLY")
        print("="*60)
        print(f"Total Documents: {len(documents)}\n")
        
        for doc in documents:
            print(f"✅ {doc['doc_id']:<20} | {doc['title']:<40} | {doc['category']}")
        
        print("\n" + "="*60)
        print("You can now test queries against these documents")
        print("="*60 + "\n")
        
    except FileNotFoundError:
        logger.error("❌ sample_kb_data.json not found!")
        logger.error("Make sure you run this script from the project root directory")
        raise
    except Exception as e:
        logger.error(f"❌ Error loading sample data: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    # Run the async function
    asyncio.run(load_sample_data())
