import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config
from db_managers import VectorDBManager, GraphDBManager
from document_processor import DocumentProcessor
from embedding_manager import EmbeddingManager
import logging
import uuid
from typing import List, Dict, Any

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataIngestionPipeline:
    """Main data ingestion pipeline for Graph RAG"""
    
    def __init__(self, config: Config = None):
        if config is None:
            config = Config()
        
        self.config = config
        
        # Initialize managers
        logger.info("Initializing Data Ingestion Pipeline...")
        
        # Embedding manager
        self.embedding_manager = EmbeddingManager(
            model_name=config.EMBEDDING_MODEL
        )
        
        # Vector DB manager
        self.vector_db = VectorDBManager(
            host=config.QDRANT_HOST,
            port=config.QDRANT_PORT,
            collection_name=config.QDRANT_COLLECTION,
            vector_size=self.embedding_manager.get_embedding_dimension()
        )
        
        # Graph DB manager
        self.graph_db = GraphDBManager(
            uri=config.NEO4J_URI,
            user=config.NEO4J_USER,
            password=config.NEO4J_PASSWORD
        )
        
        # Document processor
        self.doc_processor = DocumentProcessor(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP
        )
        
        logger.info("Pipeline initialized successfully!")
    
    def ingest_document(self, file_path: str, metadata: Dict[str, Any] = None, 
                       role: str = "user") -> str:
        """
        Ingest a document into the RAG system
        
        Args:
            file_path: Path to the document file
            metadata: Additional metadata for the document
            role: Access role for the document (admin, user, guest)
            
        Returns:
            Document ID
        """
        try:
            # Generate document ID
            doc_id = str(uuid.uuid4())
            
            # Prepare metadata
            if metadata is None:
                metadata = {}
            
            metadata.update({
                'source': file_path,
                'role': role,
                'doc_id': doc_id
            })
            
            logger.info(f"Processing document: {file_path}")
            
            # Step 1: Load and chunk document
            logger.info("Step 1: Loading and chunking document...")
            text = self.doc_processor.load_text_file(file_path)
            chunks = self.doc_processor.chunk_document(text, metadata)
            logger.info(f"Created {len(chunks)} chunks")
            
            # Step 2: Generate embeddings for chunks
            logger.info("Step 2: Generating embeddings...")
            chunk_texts = [chunk['text'] for chunk in chunks]
            embeddings = self.embedding_manager.generate_embeddings(chunk_texts)
            
            # Add embeddings to chunks
            for chunk, embedding in zip(chunks, embeddings):
                chunk['embedding'] = embedding
                chunk['role'] = role
            
            logger.info(f"Generated {len(embeddings)} embeddings")
            
            # Step 3: Store in Vector DB
            logger.info("Step 3: Storing embeddings in Vector DB...")
            self.vector_db.add_documents(chunks)
            logger.info("Embeddings stored successfully")
            
            # Step 4: Extract entities and relationships
            logger.info("Step 4: Extracting entities and relationships...")
            entities, relationships = self.doc_processor.extract_entities_advanced(text)
            
            print("Entities extracted:", len(entities))
            print("Relationships extracted:", len(relationships))

            # Add role to entities and relationships
            for entity in entities:
                entity['role'] = role
            for rel in relationships:
                rel['role'] = role
            
            logger.info(f"Extracted {len(entities)} entities and {len(relationships)} relationships")
            
            # Step 5: Store in Graph DB
            logger.info("Step 5: Storing graph data in Neo4j...")
            self.graph_db.add_document_node(doc_id, metadata)
            self.graph_db.add_entities_and_relationships(doc_id, entities, relationships)
            logger.info("Graph data stored successfully")
            
            logger.info(f"Document ingestion completed! Document ID: {doc_id}")
            return doc_id
            
        except Exception as e:
            logger.error(f"Error during document ingestion: {e}")
            raise
    
    def ingest_multiple_documents(self, file_paths: List[str], role: str = "user"):
        """Ingest multiple documents"""
        doc_ids = []
        for file_path in file_paths:
            try:
                doc_id = self.ingest_document(file_path, role=role)
                doc_ids.append(doc_id)
            except Exception as e:
                logger.error(f"Failed to ingest {file_path}: {e}")
        
        logger.info(f"Ingested {len(doc_ids)} out of {len(file_paths)} documents")
        return doc_ids
    
    def close(self):
        """Close database connections"""
        self.graph_db.close()
        logger.info("Pipeline closed")


def main():
    """Main function for testing the ingestion pipeline"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Data Ingestion Pipeline for Graph RAG')
    parser.add_argument('--file', type=str, help='Path to document file')
    parser.add_argument('--directory', type=str, help='Path to directory containing documents')
    parser.add_argument('--role', type=str, default='user', 
                       choices=['admin', 'user', 'guest'],
                       help='Access role for documents')
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = DataIngestionPipeline()
    
    try:
        if args.file:
            # Ingest single file
            doc_id = pipeline.ingest_document(args.file, role=args.role)
            print(f"\nDocument ingested successfully!")
            print(f"Document ID: {doc_id}")
        
        elif args.directory:
            # Ingest all text files in directory
            import glob
            files = glob.glob(os.path.join(args.directory, "*.txt"))
            if not files:
                print(f"No .txt files found in {args.directory}")
                return
            
            print(f"Found {len(files)} files to ingest")
            doc_ids = pipeline.ingest_multiple_documents(files, role=args.role)
            print(f"\nIngested {len(doc_ids)} documents successfully!")
        
        else:
            print("Please provide either --file or --directory argument")
            parser.print_help()
    
    finally:
        pipeline.close()


if __name__ == "__main__":
    main()
